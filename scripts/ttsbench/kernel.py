# Runs on Kaggle (free T4). Voice audition with open TTS models that allow commercial use: Dia 1.6B (Apache-2.0, Nari Labs)
# and Kyutai TTS 1.6B (CC-BY-4.0). P = {"text": "...", "dia_sentences": [...]}. Writes <model>_<voice>.wav to /kaggle/working.
import json, os, subprocess, sys, time, traceback
P = None  # PARAMS
print('params', json.dumps(P)[:500], flush=True)
os.environ['HF_HOME'] = '/tmp/hf'; OUT = '/kaggle/working'
def pip(*a): subprocess.run([sys.executable, '-m', 'pip', 'install', '-q', '-U', *a], check=True)
def run(name, fn):
    t = time.time()
    try: fn(); print(f'OK {name} {time.time() - t:.0f}s', flush=True)
    except Exception: print(f'FAIL {name}', flush=True); traceback.print_exc()

def dia():
    pip('transformers>=4.56', 'soundfile', 'accelerate')
    import torch
    from transformers import AutoProcessor, DiaForConditionalGeneration
    mid = 'nari-labs/Dia-1.6B-0626'
    proc = AutoProcessor.from_pretrained(mid); model = DiaForConditionalGeneration.from_pretrained(mid, torch_dtype=torch.float16).to('cuda')
    for seed in (1, 2):
        torch.manual_seed(seed)
        text = '[S1] ' + ' '.join(P['dia_sentences'])
        inp = proc(text=[text], padding=True, return_tensors='pt').to('cuda')
        out = model.generate(**inp, max_new_tokens=3072, guidance_scale=3.0, temperature=1.8, top_p=0.90, top_k=45)
        proc.save_audio(proc.batch_decode(out), f'{OUT}/dia_seed{seed}.wav')
    del model; torch.cuda.empty_cache()

def kyutai():
    pip('moshi>=0.2.6', 'soundfile', 'huggingface_hub')
    import numpy as np, soundfile as sf, torch
    from huggingface_hub import list_repo_files
    from moshi.models.loaders import CheckpointInfo
    from moshi.models.tts import DEFAULT_DSM_TTS_REPO, DEFAULT_DSM_TTS_VOICE_REPO, TTSModel
    files = [f for f in list_repo_files(DEFAULT_DSM_TTS_VOICE_REPO) if f.endswith('.wav')]
    print('voices', len(files), files[:40], flush=True)
    pick = [f for f in files if 'expresso' in f and ('default' in f or 'narration' in f or 'calm' in f)][:3] + [f for f in files if f.startswith('vctk/')][:1] + [f for f in files if 'ears' in f][:1]
    print('picked', pick, flush=True)
    ck = CheckpointInfo.from_hf_repo(DEFAULT_DSM_TTS_REPO)
    m = TTSModel.from_checkpoint_info(ck, n_q=32, temp=0.6, device=torch.device('cuda'), dtype=torch.float16)
    entries = m.prepare_script([P['text']], padding_between=1)
    for vf in pick:
        try:
            cond = m.make_condition_attributes([m.get_voice_path(vf)], cfg_coef=2.0)
            pcms = []
            def on_frame(frame):
                if (frame != -1).all():
                    pcm = m.mimi.decode(frame[:, 1:, :]).cpu().numpy(); pcms.append(np.clip(pcm[0, 0], -1, 1))
            with m.mimi.streaming(1): m.generate([entries], [cond], on_frame=on_frame)
            name = vf.replace('/', '_').replace('.wav', '')[:60]
            sf.write(f'{OUT}/kyutai_{name}.wav', np.concatenate(pcms, axis=-1), m.mimi.sample_rate); print('wrote', name, flush=True)
        except Exception: traceback.print_exc()

run('kyutai', kyutai)
run('dia', dia)
print('done', flush=True)
