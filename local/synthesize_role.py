"""Synthesize a line from the unified character registry; does not change voice choices."""
from pathlib import Path
import argparse,asyncio,json,os,hashlib
import edge_tts,edge_tts.communicate as communicate
from role_library import resolve_voice
async def main(a):
 selected=resolve_voice(a.role);v=selected['voice'];communicate._SSL_CTX.load_verify_locations(cafile='/etc/ssl/certs/ca-certificates.crt')
 if os.environ.get('SSL_CERT_FILE'):communicate._SSL_CTX.load_verify_locations(cafile=os.environ['SSL_CERT_FILE'])
 proxy=os.environ.get('HTTPS_PROXY') or os.environ.get('https_proxy')
 cfg={'voice':v['id'],'rate':v['rate'],'pitch':v['pitch'],'volume':v['volume']}
 a.output.parent.mkdir(parents=True,exist_ok=True)
 if a.output.exists():raise SystemExit('输出已存在，请使用新版本路径。')
 await edge_tts.Communicate(a.text,**cfg,proxy=proxy,boundary='WordBoundary').save(str(a.output))
 assert a.output.stat().st_size>0
 a.output.with_suffix('.json').write_text(json.dumps({'role':selected['id'],'text':a.text,'voice':cfg,'voice_status':v['status'],'sha256':hashlib.sha256(a.output.read_bytes()).hexdigest(),'human_listening':'pending'},ensure_ascii=False,indent=2)+'\n')
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--role',required=True);p.add_argument('--text',required=True);p.add_argument('--output',type=Path,required=True);asyncio.run(main(p.parse_args()))
