"""Analyze a real three-arm randomized email experiment, with business decision rules."""
from pathlib import Path
import argparse
import urllib.request
import numpy as np
import pandas as pd
from scipy.stats import norm,chisquare,t
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT=Path(__file__).resolve().parent
OUT=ROOT/"outputs"
SOURCE="http://www.minethatdata.com/Kevin_Hillstrom_MineThatData_E-MailAnalytics_DataMiningChallenge_2008.03.20.csv"
GROUPS=["No E-Mail","Mens E-Mail","Womens E-Mail"]
ALPHA=.05
# Example scenario: per-email cost and gross margin are not supplied in the experiment.
COST_PER_EMAIL=.05
MARGIN=.40

def download(path):
    path.parent.mkdir(exist_ok=True)
    urllib.request.urlretrieve(SOURCE,path)

def comparison(a,b,n_a,n_b,alpha):
    pa=a/n_a; pb=b/n_b
    pooled=(a+b)/(n_a+n_b)
    pooled_se=np.sqrt(pooled*(1-pooled)*(1/n_a+1/n_b))
    p=2*norm.sf(abs(pb-pa)/max(pooled_se,1e-15))
    se=np.sqrt(pa*(1-pa)/n_a+pb*(1-pb)/n_b)
    z=norm.ppf(1-alpha/2)
    return pb-pa,p,(pb-pa-z*se,pb-pa+z*se)

def revenue_ci(control,treat,alpha):
    va=control.var(ddof=1)/len(control); vb=treat.var(ddof=1)/len(treat)
    df=(va+vb)**2/(va**2/(len(control)-1)+vb**2/(len(treat)-1))
    d=treat.mean()-control.mean(); half=t.ppf(1-alpha/2,df)*np.sqrt(va+vb)
    return d,d-half,d+half

def sample_size(p0,mde,alpha,power=.8):
    p1=p0+mde; pbar=(p0+p1)/2
    return int(np.ceil((norm.ppf(1-alpha/2)*np.sqrt(2*pbar*(1-pbar))+norm.ppf(power)*np.sqrt(p0*(1-p0)+p1*(1-p1)))**2/mde**2))

def run(path):
    OUT.mkdir(exist_ok=True)
    if not path.exists(): download(path)
    d=pd.read_csv(path)
    needed={"segment","visit","conversion","spend","channel"}
    assert needed<=set(d.columns) and not d[list(needed)].isna().any().any()
    assert set(d.segment)==set(GROUPS) and len(d)==64000
    assert d.visit.isin([0,1]).all() and d.conversion.isin([0,1]).all() and d.spend.ge(0).all()
    summary=d.groupby("segment").agg(assigned_users=("segment","size"),visits=("visit","sum"),conversions=("conversion","sum"),revenue=("spend","sum")).reindex(GROUPS)
    summary["visit_rate"]=summary.visits/summary.assigned_users
    summary["conversion_rate"]=summary.conversions/summary.assigned_users
    summary["revenue_per_user"]=summary.revenue/summary.assigned_users
    srm=chisquare(summary.assigned_users).pvalue
    control=d[d.segment==GROUPS[0]]
    tests=[]
    for g in GROUPS[1:]:
        treat=d[d.segment==g]
        lift,p,ci=comparison(int(control.conversion.sum()),int(treat.conversion.sum()),len(control),len(treat),ALPHA/2)
        r,rlo,rhi=revenue_ci(control.spend,treat.spend,ALPHA/2)
        net=r*MARGIN-COST_PER_EMAIL
        tests.append({"treatment":g,"conversion_lift_pp":100*lift,"relative_conversion_lift_pct":100*lift/control.conversion.mean(),"p_raw":p,"p_bonferroni":min(1,2*p),"lift_ci_low_pp":100*ci[0],"lift_ci_high_pp":100*ci[1],"incremental_revenue_per_user":r,"revenue_ci_low":rlo,"revenue_ci_high":rhi,"scenario_net_margin_per_user":net,"scenario_break_even_email_cost":r*MARGIN,"decision": "test further (assignment imbalance)" if srm<.05 else ("candidate for rollout" if min(1,2*p)<ALPHA and ci[0]>0 and rlo*MARGIN>COST_PER_EMAIL else "not enough evidence for rollout")})
    result=pd.DataFrame(tests)
    seg=d.groupby(["segment","channel"]).agg(assigned=("segment","size"),conversion_rate=("conversion","mean"),revenue_per_user=("spend","mean")).reset_index()
    summary.to_csv(OUT/"arm_metrics.csv",float_format="%.6f")
    result.to_csv(OUT/"experiment_comparisons.csv",index=False,float_format="%.8f")
    seg.to_csv(OUT/"exploratory_channel_breakdown.csv",index=False,float_format="%.6f")
    pd.DataFrame([{"total_users":len(d),"sample_ratio_mismatch_pvalue":srm,"alpha_familywise":ALPHA,"comparisons":2,"cost_per_email_assumed":COST_PER_EMAIL,"gross_margin_assumed":MARGIN,"sample_size_per_arm_for_half_pp_lift":sample_size(control.conversion.mean(),.005,ALPHA/2)}]).to_csv(OUT/"experiment_checks.csv",index=False)
    fig,ax=plt.subplots(1,2,figsize=(10,4),layout="constrained")
    ax[0].bar(["Control","Men's","Women's"],100*summary.conversion_rate,color=["#94a3b8","#2563eb","#0f766e"]); ax[0].set_title("Conversion by randomized group"); ax[0].set_ylabel("Conversion (%)")
    point=result.conversion_lift_pp.to_numpy(); lo=result.lift_ci_low_pp.to_numpy(); hi=result.lift_ci_high_pp.to_numpy()
    ax[1].errorbar(point,[0,1],xerr=[point-lo,hi-point],fmt="o",color="#1e40af",capsize=5); ax[1].axvline(0,color="gray",ls="--"); ax[1].set_yticks([0,1],["Men's vs control","Women's vs control"]); ax[1].set_title("Conversion lift (97.5% CI)"); ax[1].set_xlabel("Percentage points")
    fig.savefig(OUT/"experiment_dashboard.png",dpi=150); plt.close(fig)
    lines=["# Executive recommendation",f"- Randomized test: {len(d):,} assigned customers; equal-allocation sample ratio check p={srm:.4f}.",f"- Control conversion rate: {100*control.conversion.mean():.2f}%. Familywise alpha 0.05; two control comparisons, Bonferroni adjustment."]
    for row in result.itertuples():
        lines.append(f"- {row.treatment}: {row.conversion_lift_pp:.2f} percentage-point conversion lift (adjusted p={row.p_bonferroni:.4g}); incremental revenue per assigned customer {row.incremental_revenue_per_user:.3f} source currency units; decision: {row.decision}.")
    lines.extend([f"- Illustrative break-even: assumes {MARGIN:.0%} gross margin and {COST_PER_EMAIL:.2f} cost per email. These are not known campaign economics.", "- Revenue is secondary; exploratory channel breakdowns are descriptive, not confirmed subgroup effects. Monitor unsubscribe rate, delivery cost and repeat behavior before rollout.", "- This is historical randomized experiment data, not an experiment run by the portfolio author."])
    (OUT/"business_summary.md").write_text("\n".join(lines)+"\n",encoding="utf-8")
    print(result[["treatment","conversion_lift_pp","p_bonferroni","decision"]].to_string(index=False))
if __name__=="__main__":
    ap=argparse.ArgumentParser()
    ap.add_argument("--data",type=Path,default=ROOT/"data/hillstrom.csv")
    run(ap.parse_args().data)
