from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from pathlib import Path
import json, os
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split
from sklearn.metrics import r2_score, mean_absolute_error
from plotly.offline import get_plotlyjs
ROOT=Path(__file__).resolve().parent
os.chdir(ROOT)
df=pd.read_csv(ROOT/'students.csv'); features=['study_hours','attendance','previous_marks','sleep_hours']
a,b,c,d=train_test_split(df[features],df.final_marks,test_size=.2,random_state=42)
model=RandomForestRegressor(n_estimators=100,random_state=42).fit(a,c); p=model.predict(b)
class Handler(SimpleHTTPRequestHandler):
 def send_data(self,data,typ='application/json'):
  body=data.encode(); self.send_response(200); self.send_header('Content-Type',typ); self.send_header('Content-Length',str(len(body))); self.end_headers(); self.wfile.write(body)
 def do_GET(self):
  if self.path=='/api/data': self.send_data(json.dumps(dict(rows=df.to_dict('records'),r2=r2_score(d,p),mae=mean_absolute_error(d,p),importance=model.feature_importances_.tolist(),actual=d.tolist(),pred=p.tolist())))
  elif self.path=='/plotly.js': self.send_data(get_plotlyjs(),'application/javascript')
  else: super().do_GET()
 def do_POST(self):
  if self.path!='/api/predict': self.send_error(404); return
  try:
   x=json.loads(self.rfile.read(int(self.headers['Content-Length']))); v=[float(x[k]) for k in features]; self.send_data(json.dumps({'score':float(model.predict(pd.DataFrame([v],columns=features))[0])}))
  except Exception: self.send_error(400,'Invalid input')
if __name__ == '__main__':
    port = int(os.environ.get("PORT", 8765))
    print(f"EduPulse AI running on port {port}", flush=True)
    ThreadingHTTPServer(("0.0.0.0", port), Handler).serve_forever()

