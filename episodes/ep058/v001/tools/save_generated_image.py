"""Archive an imagegen result and its exact prompt/reference provenance."""
import hashlib
import json
import shutil
import sys
from pathlib import Path

out = Path(__file__).resolve().parents[1]
shot_id = int(sys.argv[1])
source_path = Path(sys.argv[2])
prompt_path = out / 'prompts' / f'shot_{shot_id:02}.json'
prompt = json.loads(prompt_path.read_text())
target = out / 'images' / f'shot_{shot_id:02}.png'
shutil.copy2(source_path, target)
digest = hashlib.sha256(target.read_bytes()).hexdigest()
entry = {
    'shot_id': shot_id,
    'source': 'OpenAI image_gen',
    'source_file': str(source_path),
    'sha256': digest,
    'prompt': prompt['prompt'],
    'planned_reference_paths': prompt['reference_paths'],
    'references_loaded': prompt['reference_paths'],
    'archived_input_versions': {},
}
(target.with_suffix('.source.json')).write_text(json.dumps(entry, ensure_ascii=False, indent=2) + '\n')
print(f'ARCHIVED shot_{shot_id:02} {digest}')
