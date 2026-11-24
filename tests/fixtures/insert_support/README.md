# DST cartridge locator regression surfaces

The compressed JSON files contain the two raw local surfaces (in millimetres), source reference and candidate SHA captured after reopening the native cartridge candidates. Both objects use fixture coordinates. The files retain the saved triangulation without mesh repair or simplification.

The first locator on the inner web passed the annular support and stop material samples but intersected the correctly oriented cartridge. The corrected stop bears against the outside wall. The regression invokes the candidate's post-save geometry checks with each version's own locator coordinates.

| Fixture | Native workflow ID | Expected result |
| --- | --- | --- |
| interfering.json.gz | 3558dd950e194d6db68659a01686e4ed | Reject. The first correctly aligned height has about 12.65 mm³ shared material. |
| corrected.json.gz | 4097f4009f3245b1b5727c91772b2f2c | Pass the four correctly oriented heights and seven displaced or rotated controls. |
