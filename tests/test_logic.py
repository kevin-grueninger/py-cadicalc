"""Tests for the logic module including score calculation."""

from datetime import date

from pytest import fixture

from cadicalc.patient.patient import Parameters


@fixture
def parameters_vasc() -> Parameters:
    """Return a Parameters object for CHA₂DS₂-VASc score calculation."""
    from cadicalc.patient import (
        AntiplateletTherapy,
        BloodPressure,
        Cholesterol,
        Diuretics,
        Dob,
        EmbolicVascularOcclusion,
        Ethnicity,
        HeartInsufficiency,
        MaybeUnknown,
        Region,
        Sex,
        SmokingStatus,
        Statins,
    )

    return Parameters(
        dob=Dob(date(1994, 8, 18)),
        sex=Sex.Male,
        ethnicity=Ethnicity.Europe,
        height=180.0,
        weight=80.0,
        bmi=200,
        region=Region.get_region("Germany"),
        smoking_status=SmokingStatus.Former,
        arterial_hypertonia=None,
        blood_pressure=BloodPressure(0, 0),
        diabetis_mellitus=None,
        alcohol_consumption=False,
        time_since_first_event=0.0,
        coronal_heart_disease=False,
        myokardial_infarction=False,
        heart_insufficiency=HeartInsufficiency(
            first_diagnosis=date.today(),
            treatment_in_hospital=MaybeUnknown(True),
            nyha_stage=HeartInsufficiency.NyhaStage.StageI,
        ),
        lvef=0,
        atrial_fibrillation=False,
        pavk=False,
        embolic_vascular_occlusion=EmbolicVascularOcclusion("", ""),
        stroke=False,
        tia=date.today(),
        cerebral_hemorrhage=False,
        aortic_plaques=False,
        abdominal_aortic_aneurysm=False,
        pulmonary_embolism=False,
        previous_bleeding=False,
        chronic_kidney_insufficiency=False,
        chronic_lung_disease=False,
        chronic_liver_disease=False,
        cardiac_device_implantation=False,
        antiplatelet_therapy=AntiplateletTherapy("", "", "", ""),
        ace_inhibitor=False,
        angiotensin_receptor_blocker=False,
        mineralocorticoid_receptor_antagonist=False,
        sacubitril_valsartan=False,
        sglt_inhibitor=False,
        beta_blocker=False,
        diuretics=Diuretics(False, "", "", ""),
        calcium_channel_blocker=False,
        statins=Statins([], [], [], [], [], []),
        ezetimibe=False,
        pcsk9_inhibitor=False,
        sodium=0.0,
        creatinine=0.0,
        egfr=0.0,
        cystatin_c=0.0,
        gdf_15=0.0,
        total_bilirubin=0.0,
        alt=0.0,
        ast=0.0,
        troponin_t_hs_ctnt=0.0,
        nt_probnp=0.0,
        st2=0.0,
        hs_crp=0.0,
        cholesterol=Cholesterol(0, 0, 0),
        hemoglobin=0.0,
    )


def test_chads_vasc_low_risk(parameters: Parameters) -> None:
    """Test the CHA₂DS₂-VASc score calculation for a low risk patient."""
    pass


def test_chads_vasc_intermediate_risk(parameters: Parameters) -> None:
    """Test the CHA₂DS₂-VASc score calculation for an intermediate risk patient."""
    pass


def test_chads_vasc_high_risk(parameters: Parameters) -> None:
    """Test the CHA₂DS₂-VASc score calculation for a high risk patient."""
    pass


def test_chads_vasc_age_75(parameters: Parameters) -> None:
    """Test the CHA₂DS₂-VASc score calculation for a patient aged 75."""
    pass


def test_chads_vasc_age_65_74(parameters: Parameters) -> None:
    """Test the CHA₂DS₂-VASc score calculation for a patient aged 65-74."""
    pass


def test_chads_vasc_female(parameters: Parameters) -> None:
    """Test the CHA₂DS₂-VASc score calculation."""
    pass
