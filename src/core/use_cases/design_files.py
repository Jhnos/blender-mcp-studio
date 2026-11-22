"""Caller-supplied files for the design use cases: one gate, the import caps, no host paths out.

``DesignPipeline.check_meshes`` and ``slice_file`` take paths from a remote host. They pass the
ModelSpec parser's own path gate (``resolve_artifact_file``) and the ``ImportLimits`` caps, and
everything handed back is relative to an artifact root or the runs directory.
"""

from __future__ import annotations

import re
import tempfile
from dataclasses import dataclass, replace
from pathlib import Path

from src.core.domain.mesh_integrity import MeshIntegrityReport
from src.core.domain.model_spec import ModelSpecError, is_hidden_path, resolve_artifact_file
from src.core.domain.slicing import SliceResult


@dataclass(frozen=True, slots=True)
class ResolvedFile:
    absolute: Path
    display: str  # relative to the artifact root the file was found in


def relative_path(path: str | Path, bases: tuple[Path, ...]) -> str:
    """The one relativiser: ``path`` relative to the first base holding it, else its name.

    Never returns a host path: anything outside every base is reduced to its file name.
    """
    resolved = Path(path).resolve()
    for base in bases:
        anchor = base.resolve()
        if resolved.is_relative_to(anchor):
            return resolved.relative_to(anchor).as_posix()
    return Path(path).name


def resolve_inputs(
    paths: tuple[str, ...],
    *,
    suffix: str,
    roots: tuple[Path, ...],
    max_count: int,
    max_bytes: int,
    max_total_bytes: int | None = None,
) -> tuple[ResolvedFile, ...]:
    """Blocking: gate every path, then enforce the file-count and byte-size caps."""
    if not paths:
        raise ModelSpecError("at least one path is required")
    if len(paths) > max_count:
        raise ModelSpecError(f"{len(paths)} files exceed the {max_count} file limit")
    found: list[ResolvedFile] = []
    total = 0
    for raw in paths:
        try:
            absolute = resolve_artifact_file(raw, suffix=suffix, roots=roots)
        except ModelSpecError as exc:
            raise ModelSpecError(f"{raw}: {exc}") from exc
        display = relative_path(absolute, roots)
        size = absolute.stat().st_size
        if size > max_bytes:
            raise ModelSpecError(f"{display}: {size} bytes exceeds the {max_bytes} byte limit")
        total += size
        found.append(ResolvedFile(absolute, display))
    if max_total_bytes is not None and total > max_total_bytes:
        raise ModelSpecError(
            f"{total} bytes in total exceed the {max_total_bytes} byte total limit"
        )
    return tuple(found)


class PathScrubber:
    """Replace known host prefixes in free text (adapter messages, log tails)."""

    def __init__(self, roots: tuple[Path, ...], runs_dir: Path) -> None:
        pairs: dict[str, str] = {}
        for directory in (*roots, runs_dir):
            pairs[str(directory.resolve())] = ""
            if directory.is_absolute():
                pairs[str(directory)] = ""
        pairs[tempfile.gettempdir()] = "tmp/"
        pairs[str(Path(tempfile.gettempdir()).resolve())] = "tmp/"
        pairs[str(Path.home())] = "~/"
        self._pairs = sorted(
            ((prefix, repl) for prefix, repl in pairs.items() if prefix not in ("", "/")),
            key=lambda pair: len(pair[0]),
            reverse=True,
        )

    def text(self, value: str, extra: tuple[str, ...] = ()) -> str:
        """Strip the known prefixes plus ``extra`` directories (e.g. the slicer's)."""
        pairs = sorted(
            [*self._pairs, *((d, "") for d in extra if d not in ("", "/"))],
            key=lambda pair: len(pair[0]),
            reverse=True,
        )
        for prefix, repl in pairs:
            value = value.replace(prefix + "/", repl)
        return value


def scrub_logs(print_dir: Path, scrub: PathScrubber, extra: tuple[str, ...] = ()) -> None:
    """Rewrite every ``*.log`` under ``print_dir`` in place with host prefixes removed.

    Third-party slicer logs are downloadable and packaged, so their bytes are an exit too.
    ``extra`` is the same slicer-directory list ``DesignPipeline.clean`` strips from messages
    (the logs name the slicer's own install path). Text only: UTF-8 with replacement on read,
    UTF-8 on write; the files stay where they are.
    """
    if not print_dir.is_dir():
        return
    for log in sorted(print_dir.rglob("*.log")):
        if log.is_file() and not log.is_symlink():
            text = log.read_text(encoding="utf-8", errors="replace")
            log.write_text(scrub.text(text, extra), encoding="utf-8")


def relative_report(
    report: MeshIntegrityReport, found: tuple[ResolvedFile, ...], scrub: PathScrubber
) -> MeshIntegrityReport:
    """Verdict paths and error texts relative to their artifact root."""
    shown = {str(f.absolute): f.display for f in found}
    verdicts = []
    for verdict in report.verdicts:
        display = shown.get(verdict.path)
        error = verdict.error
        if error is not None:
            if display is not None:
                error = error.replace(verdict.path, display)
            error = scrub.text(error)
        verdicts.append(replace(verdict, path=display or scrub.text(verdict.path), error=error))
    return MeshIntegrityReport(tuple(verdicts))


def relative_slice(result: SliceResult, runs_dir: Path, scrub: PathScrubber) -> SliceResult:
    """Output paths relative to the runs dir (``<run_id>/print/<name>``); message scrubbed."""

    def rel(path: str | None) -> str | None:
        return relative_path(path, (runs_dir,)) if path else None

    return replace(
        result,
        output_3mf=rel(result.output_3mf),
        settings_json=rel(result.settings_json),
        log_path=rel(result.log_path) or "",
        message=scrub.text(result.message),
    )


_NATIVE_PUBLIC_FILES = frozenset(
    {
        "spec.json",
        "native-request.json",
        "report.json",
        "import.json",
        "geometry.json",
        "manifest.json",
    }
)
_NATIVE_PUBLIC_DIRS = frozenset({"native-product", "print"})


def public_run_file(run_dir: Path, path: Path) -> bool:
    """Native jobs expose delivery artifacts, never execution inputs or private receipts."""
    root = run_dir.resolve()
    target = path.resolve()
    if not target.is_relative_to(root):
        return False
    relative = target.relative_to(root)
    if (root / "native-execution" / "pending.json").exists() and not (
        root / "native-request.json"
    ).exists():
        # Closed modeling workflows share downloads, never expose private execution receipts.
        return relative.as_posix() in {
            "native-execution/candidate.blend",
            "native-execution/changed-surfaces.json",
        } or (
            len(relative.parts) == 3
            and relative.parts[:2] == ("native-execution", "views")
            and re.fullmatch(r"(part|static)-[a-z]+\.png", relative.parts[2]) is not None
        )
    if not (root / "native-request.json").exists():
        return True  # Existing imported jobs retain their established download contract.
    relative = target.relative_to(root)
    if not relative.parts or is_hidden_path(relative.parts):
        return False
    return relative.as_posix() in _NATIVE_PUBLIC_FILES or relative.parts[0] in _NATIVE_PUBLIC_DIRS


RUN_ID = re.compile(r"[0-9a-f]{32}")


def resolve_run_file(runs_dir: Path, run_id: str, name: str) -> Path:
    """One download boundary for both delivery protocols and all job types."""
    if not RUN_ID.fullmatch(run_id):
        raise ValueError("run_id must be 32 lowercase hex characters")
    run_dir = (runs_dir / run_id).resolve()
    target = (run_dir / name).resolve()
    if not target.is_relative_to(run_dir):
        raise ValueError(f"{name}: outside the run directory")
    if not public_run_file(run_dir, target):
        raise ValueError(f"{name}: outside the public run files")
    return target
