"""Delete local JSON only after explicit --confirm."""
import argparse
from common import path
def main():
 p=argparse.ArgumentParser(); p.add_argument("--confirm",action="store_true"); a=p.parse_args()
 if not a.confirm: raise SystemExit("Not deleted. Review target and pass --confirm.")
 x=path()
 if x.exists(): x.unlink()
 print("Deleted",x)
if __name__=="__main__": main()
