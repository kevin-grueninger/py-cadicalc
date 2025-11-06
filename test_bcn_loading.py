"""Test if BCN Bio score can be loaded from rules file."""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

from cadicalc.score.importer import ScoreImporter

def test_bcn_bio_loading():
    """Test that BCN Bio score can be loaded from the rules file."""
    print("Testing BCN Bio Score Loading")
    print("="*70)
    
    # Create importer with scores directory
    scores_dir = Path(__file__).parent / "resources" / "data" / "scores"
    importer = ScoreImporter(scores_dir)
    
    # Get all available scores
    scores = importer.get_available_scores()
    print(f"\nTotal scores available: {len(scores)}")
    print(f"Score names: {scores}")
    
    # Check if BCN Bio is available (either name works)
    bcn_name = None
    if "BCN Bio-HF" in scores:
        bcn_name = "BCN Bio-HF"
        print("\n✓ BCN Bio-HF found in available scores!")
    elif "BCN-BIO Score Calculation Rules - Version 2 (2018)" in scores:
        bcn_name = "BCN-BIO Score Calculation Rules - Version 2 (2018)"
        print(f"\n✓ BCN Bio found with name: '{bcn_name}'")
    else:
        print("\n✗ BCN Bio NOT found in available scores with either name")
        print("  This suggests the rules file is not being loaded properly")
        return False
    
    # Try to load BCN Bio score - try both possible names
    print("\nAttempting to load BCN Bio score...")
    
    # Try the SCORE_NAME first
    bcn_score = importer.get_score("BCN Bio-HF")
    if bcn_score is None:
        # Try the full title name
        bcn_score = importer.get_score("BCN-BIO Score Calculation Rules - Version 2 (2018)")
    
    if bcn_score:
        print(f"✓ BCN Bio score loaded successfully!")
        print(f"  Score type: {type(bcn_score)}")
        
        # Check if it has required attributes
        if hasattr(bcn_score, 'functions'):
            print(f"  Number of functions: {len(bcn_score.functions)}")
        if hasattr(bcn_score, 'required_parameters'):
            print(f"  Number of required parameters: {len(bcn_score.required_parameters)}")
            
        return True
    else:
        print(f"✗ Could not load BCN Bio score with either name")
        return False

def test_bcn_bio_calculation():
    """Test that BCN Bio score can calculate a result."""
    print("\n" + "="*70)
    print("Testing BCN Bio Calculation")
    print("="*70)
    
    scores_dir = Path(__file__).parent / "resources" / "data" / "scores"
    importer = ScoreImporter(scores_dir)
    
    try:
        # Try both possible names
        bcn_score = importer.get_score("BCN Bio-HF")
        if bcn_score is None:
            bcn_score = importer.get_score("BCN-BIO Score Calculation Rules - Version 2 (2018)")
        
        if not bcn_score:
            print("\n✗ Could not find BCN Bio score")
            return False
        
        # Test with default parameters from the rules file
        test_params = {
            "age": 70,
            "female": 0,
            "nyha": 2,
            "lvef": 35,
            "sodium": 139,
            "egfr": 51,
            "hemoglobin": 12.9,
            "sbp": 120,
            "hf_duration": 24,
            "diabetes": 0,
            "copd": 0,
            "cabg": 0,
            "betablocker": 1,
            "acei_arb": 1,
            "statin": 1,
            "loop_diuretic": 1,
            "spironolactone": 1,
            "allopurinol": 0,
            "hospitalization_last_year": 1,
            "nitrate": 0,
            # Biomarkers (optional parameters - use 0 to indicate not available)
            "ntprobnp": 0,
            "hs_ctnt": 0,  # high-sensitivity cardiac troponin
            "st2": 0
        }
        
        print("\nInput parameters:")
        for key, value in test_params.items():
            print(f"  {key}: {value}")
        
        # Calculate score
        print("\nCalculating score...")
        result = bcn_score.evaluate(test_params)
        
        print(f"\n✓ Calculation successful!")
        print(f"  Result type: {type(result)}")
        if 'score' in result:
            print(f"  Score value: {result['score']}")
        else:
            print(f"  Result: {result}")
        
        return True
        
    except Exception as e:
        print(f"\n✗ Error calculating BCN Bio score: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success1 = test_bcn_bio_loading()
    success2 = test_bcn_bio_calculation() if success1 else False
    
    print("\n" + "="*70)
    if success1 and success2:
        print("✓ All BCN Bio tests passed!")
    else:
        print("✗ Some tests failed")
    print("="*70)
