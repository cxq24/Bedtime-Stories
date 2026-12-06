"""Generate a new line with a selected cast voice; auditions are not voice-clone models.

Requires Python and edge-tts==7.3.1. This file does not run until invoked explicitly.
Example: python tools/synthesize_line.py --role pipi --text '我来帮你。' --output pipi_line.mp3
Use the voice only after the cast choice is approved; update cast_manifest.json when replacing a candidate.
"""
import argparse,asyncio,json,os,hashlib
from pathlib import Path
import edge_tts
import edge_tts.communicate as communicate

async def main(args):
 root=Path(__file__).resolve().parents[1]
 data=json.loads((root/'cast_manifest.json').read_text())
 role=next((r for r in data['cast'] if r['id']==args.role),None)
 if role is None:raise SystemExit('Unknown speaker ID: '+args.role)
 config={k:role['voice'][k] for k in ('rate','pitch','volume')}
 config['voice']=role['voice']['id']
 if os.environ.get('SSL_CERT_FILE'):
  communicate._SSL_CTX.load_verify_locations(cafile=os.environ['SSL_CERT_FILE'])
 proxy=os.environ.get('HTTPS_PROXY') or os.environ.get('https_proxy')
 await edge_tts.Communicate(args.text,**config,proxy=proxy).save(str(args.output))
 if not args.output.exists() or args.output.stat().st_size==0:raise SystemExit('No audio generated')
 metadata={'speaker_id':args.role,'text':args.text,'parameters':config,'voice_status':role['voice']['status'],'audio_sha256':hashlib.sha256(args.output.read_bytes()).hexdigest()}
 args.output.with_suffix('.json').write_text(json.dumps(metadata,ensure_ascii=False,indent=2)+'\n')
 print(args.output)

if __name__=='__main__':
 parser=argparse.ArgumentParser(description=__doc__)
 parser.add_argument('--role',required=True)
 parser.add_argument('--text',required=True)
 parser.add_argument('--output',required=True,type=Path)
 asyncio.run(main(parser.parse_args()))
