"""Bind the semantic rainfall field to the provider's column name, before GB forecasts."""
import argparse
import json
import cohort04
cohort04.GB_COLS=("discharge_spec","precipitation","pet","temperature")
from stage import phase, compose
from run04 import verify
def main():
    a=argparse.ArgumentParser()
    a.add_argument("mode",choices=("cohort","verify","camels_gb","compose"))
    x=a.parse_args()
    if x.mode=="cohort":
        print(json.dumps(cohort04.build(),indent=2,ensure_ascii=False))
    elif x.mode=="verify":
        verify();print("Source hashes and 90 cohort members verified.")
    elif x.mode=="camels_gb":phase(x.mode)
    else:compose()
if __name__=="__main__":main()
