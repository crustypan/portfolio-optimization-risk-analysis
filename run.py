"""Run the study or execute its five narratives. See README for environment setup."""
import argparse
import json
import os
import sys
from pathlib import Path

import nbformat
from nbclient import NotebookClient
import pandas as pd

from src.data import BASE, CFG, load
from src.evidence import analyze
from src.figures import render


def write_table(frame,path, index=False, precision="%.12g"):
    frame.to_csv(path,index=index,float_format=precision,date_format="%Y-%m-%d",lineterminator="\n")


def run(raw,audit):
    lv,r,rf,coverage,distribution,citations=load(raw)
    t,p=analyze(lv,r,rf)
    t.update(coverage=coverage,distribution_check=pd.DataFrame([distribution]),input_sources=citations)
    out=BASE/"results"
    out.mkdir(exist_ok=True)
    audit.mkdir(exist_ok=True,parents=True)
    for name,df in t.items():
        write_table(df,out/(name+".csv"))
    for name,df in p.items():
        write_table(df,audit/(name+".csv"),index=name!="daily_ledger",precision="%.17g")
    write_table(rf,audit/"cash_proxy.csv",True,"%.17g")
    write_table(r,audit/"asset_returns.csv",True,"%.17g")
    render(BASE/"figures",t,p)
    from src.report import write_report
    write_report(t,p,rf,raw)
    print(f"{len(r)} asset-return intervals; {len(p['growth'])-1} evaluation sessions.")


def notebooks(raw,audit):
    # Create the requested directories before IPython checks its parent for writability.
    for key in ("IPYTHONDIR", "JUPYTER_DATA_DIR", "JUPYTER_CONFIG_DIR", "JUPYTER_RUNTIME_DIR"):
        if os.environ.get(key):
            Path(os.environ[key]).mkdir(parents=True,exist_ok=True)
    os.environ["PORTFOLIO_RAW"]=str(raw)
    os.environ["PORTFOLIO_AUDIT"]=str(audit)
    for path in sorted((BASE/"notebooks").glob("*.ipynb")):
        nb=nbformat.read(path,as_version=4)
        client=NotebookClient(nb,timeout=180,kernel_name="python3",resources={"metadata":{"path":str(BASE/"notebooks")}},
                              record_timing=False)
        client.execute()
        # Compute on the active interpreter; strip host-dependent version details.
        nb.metadata["language_info"]={"name":"python"}
        nbformat.write(nb,path)
        print("Executed",path.name,flush=True)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage",choices=["study","notebooks"])
    parser.add_argument("--raw",required=True,type=Path)
    parser.add_argument("--audit",required=True,type=Path)
    args=parser.parse_args()
    {"study":run,"notebooks":notebooks}[args.stage](args.raw.resolve(),args.audit.resolve())

