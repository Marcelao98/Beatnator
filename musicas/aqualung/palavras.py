"""Acha na voz separada onde ele canta "Aqualung" (para os picotes) → dados/picotes.json.  Uso: python palavras.py"""
import json, pathlib
import librosa
from faster_whisper import WhisperModel
D = pathlib.Path(__file__).parent / 'dados'
m = WhisperModel('small', device='cpu', compute_type='int8', cpu_threads=4)
seg, _ = m.transcribe(librosa.load(str(D / 'vocals.wav'), sr=16000)[0], language='en', word_timestamps=True, vad_filter=True, initial_prompt='Aqualung', condition_on_previous_text=False)
A = []; B = json.load(open(D / 'batidas.json'))['lisa']; n = 0
for s in seg:
    for w in s.words:
        n += 1
        if 'qua' in w.word.lower() or 'lung' in w.word.lower(): A.append((round(w.start, 2), round(w.end, 2), w.word.strip(), round(w.probability, 2)))
json.dump(A, open(D / 'picotes.json', 'w')); print(n, 'palavras;', len(A), 'vezes:'); [print(' ', a) for a in A]
