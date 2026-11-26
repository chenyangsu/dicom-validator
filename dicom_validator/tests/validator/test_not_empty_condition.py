import pytest
from pydicom import uid

from dicom_validator.tests.utils import has_tag_error
from dicom_validator.validator.validation_result import ErrorCode

pytestmark = pytest.mark.usefixtures("disable_logging")


class TestNotEmptyCondition:
    """Regression tests for ConditionOperator.NotEmpty with empty DICOM elements."""

    @pytest.mark.tag_set(
        {
            "SOPClassUID": uid.CTImageStorage,
            "PatientName": "Doe^Jane",
            "PatientID": "123",
            "ResponsiblePerson": "",
        }
    )
    def test_empty_pn_does_not_satisfy_not_empty_condition(self, validator):
        # PS3.3 C.7.1.1: Responsible Person Role (0010,2298) is required if
        # Responsible Person (0010,2297) is present and has a value.
        result = validator.validate()
        assert not has_tag_error(
            result,
            "Patient",
            0x0010_2298,
            ErrorCode.TagMissing,
        )

    @pytest.mark.tag_set(
        {
            "SOPClassUID": uid.CTImageStorage,
            "PatientName": "Doe^Jane",
            "PatientID": "123",
            "ResponsiblePerson": "Smith^John",
        }
    )
    def test_non_empty_pn_satisfies_not_empty_condition(self, validator):
        result = validator.validate()
        assert has_tag_error(
            result,
            "Patient",
            0x0010_2298,
            ErrorCode.TagMissing,
        )

    @pytest.mark.tag_set(
        {
            "SOPClassUID": uid.RTPlanStorage,
            "BeamSequence": [
                {
                    "CompensatorSequence": [
                        {
                            "MaterialID": "",
                        }
                    ]
                }
            ],
        }
    )
    def test_empty_string_does_not_satisfy_not_empty_condition(self, validator):
        # PS3.3 C.8.8.14: Compensator Milling Tool Diameter (300A,02E8) /
        # Compensator Divergence (300A,02E0) / Compensator Thickness Data (300A,00EC):
        # (300A,00EC) is required if Material ID (300A,00E1) is non-zero length,
        # and otherwise may be present if Material ID is zero-length.
        result = validator.validate()
        assert not has_tag_error(
            result,
            "RT Beams",
            0x300A_00EC,
            ErrorCode.TagMissing,
        )
