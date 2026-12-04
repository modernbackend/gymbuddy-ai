"""Generate editable starter plans."""
import argparse,json
from common import load,save
S={"full_body":[("A",["Goblet squat","Dumbbell bench press","Seated cable row","Romanian deadlift"]),("B",["Split squat","Overhead press","Lat pulldown","Hip thrust"])],"upper_lower":[("Upper",["Dumbbell bench press","Row","Overhead press","Pulldown"]),("Lower",["Goblet squat","Romanian deadlift","Hip thrust"])],"PPL":[("Push",["Chest press","Overhead press","Lateral raise"]),("Pull",["Pulldown","Seated row","Curl"]),("Legs",["Squat","Leg curl","Calf raise"])],"5x5":[("A",["Squat","Bench press","Row"]),("B",["Deadlift","Overhead press","Pulldown"])],"A/B/C/D":[("A",["Squat","Bench"]),("B",["Row","RDL"]),("C",["Press","Pulldown"]),("D",["Lunge","Hip thrust"])]}
def main():
 p=argparse.ArgumentParser(); p.add_argument("--split",choices=S,default="full_body"); p.add_argument("--days",type=int,default=3); a=p.parse_args()
 d=load(); row={"name":"Starter "+a.split,"split":a.split,"sessions_per_week":a.days,"rotation_mode":True,"sessions":[{"name":n,"exercises":e} for n,e in S[a.split]],"progression_rule":"Add reps within range before small load increase."}; d["plans"].append(row); save(d); print(json.dumps(row,indent=2))
if __name__=="__main__": main()
