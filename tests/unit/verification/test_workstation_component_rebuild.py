import pytest

from scripts.verify.workstation_component_inventory import (
    LINK_PARENTS,
    require_link_parents,
    require_source,
)


def test_wrong_release_is_rejected() -> None:
    require_source("r4", "r4")
    with pytest.raises(ValueError, match="source SHA-256"):
        require_source("r2", "r4")


def test_wrong_controller_is_rejected_even_if_all_controllers_exist() -> None:
    require_link_parents(LINK_PARENTS)
    with pytest.raises(ValueError, match="S_capillary_upper.*parent controller"):
        require_link_parents(
            {**LINK_PARENTS, "S_capillary_upper": LINK_PARENTS["S_capillary_upper_follower"]}
        )
