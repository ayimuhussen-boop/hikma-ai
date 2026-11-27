#!/usr/bin/env python3
"""HIKMA V8 backend starter. Keep API keys in environment variables, never in HTML."""
import json, os, urllib.request, urllib.error
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

API_URL=os.environ.get('HIKMA_API_URL','https://api.groq.com/openai/v1/chat/completions')
MODEL=os.environ.get('HIKMA_MODEL','llama-3.3-70b-versatile')
KEY=os.environ.get('HIKMA_API_KEY','')
class Handler(SimpleHTTPRequestHandler):
    def do_POST(self):
        if self.path!='/api/chat': self.send_error(404); return
        if not KEY:
            self.reply(503,{'error':'Backend is running, but API key/provider configuration is not set.'}); return
        try:
            n=int(self.headers.get('Content-Length','0')); data=json.loads(self.rfile.read(n))
            user=(data.get('message') or '').strip()
            if not user: self.reply(400,{'error':'Message is empty'}); return
            system='You are Hikma, a helpful bilingual Amharic and English assistant. Reply in the language the user used. Keep answers concise and friendly.'
            payload={'model':MODEL,'messages':[{'role':'system','content':system},{'role':'user','content':user}],'temperature':0.7}
            req=urllib.request.Request(API_URL,data=json.dumps(payload).encode(),headers={'Authorization':'Bearer '+KEY,'Content-Type':'application/json'},method='POST')
            with urllib.request.urlopen(req,timeout=45) as res: out=json.loads(res.read().decode())
            reply=out.get('choices',[{}])[0].get('message',{}).get('content','')
            self.reply(200,{'reply':reply})
        except urllib.error.HTTPError as e: self.reply(502,{'error':'AI provider returned HTTP '+str(e.code)})
        except Exception as e: self.reply(500,{'error':str(e)[:180]})
    def reply(self,status,obj):
        b=json.dumps(obj,ensure_ascii=False).encode(); self.send_response(status); self.send_header('Content-Type','application/json; charset=utf-8'); self.send_header('Content-Length',str(len(b))); self.send_header('Access-Control-Allow-Origin','null'); self.end_headers(); self.wfile.write(b)
if __name__=='__main__':
    print('HIKMA server: http://127.0.0.1:8088')
    ThreadingHTTPServer(('127.0.0.1',8088),Handler).serve_forever()
