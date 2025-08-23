import librosa as lb
import sounddevice as sd
import os
import soundfile as sf
import mido as md
import numpy as np
import tkinter as tk
from tkinter import filedialog

def autorec(filename, note, velocity,channels,port,samplerate,blocksize,silence_threshold,silence_duration):
    buffer = []
    silent_blocks = 0
    required_silent_blocks = int(silence_duration * samplerate / blocksize)

    # armo stream
    with sd.InputStream(channels=channels, samplerate=samplerate, blocksize=blocksize) as stream:
        
        # mando nota
        port.send(md.Message('note_on', note=note, velocity=velocity))
        
        while True:
            data, _ = stream.read(blocksize)
            buffer.append(data.copy())
            
            # calcolo energia RMS
            rms = np.sqrt(np.mean(data**2))
            if rms < silence_threshold:
                silent_blocks += 1
            else:
                silent_blocks = 0
            
            if silent_blocks >= required_silent_blocks:
                break
        
        port.send(md.Message('note_off', note=note, velocity=0))
    
    # concateno e salvo
    audio = np.concatenate(buffer, axis=0)
    trimmed = lb.effects.trim(audio,frame_length= 64, hop_length= 32)
    sf.write(filename, trimmed, samplerate)

keylist = {
    0: "bassdrum",
    1: "brushes"
}

def autosampler(foldname,vellist,keylist, channels,port,samplerate,blocksize,silence_threshold,silence_duration):
    root = tk.Tk()
    root.withdraw()  # nasconde la finestra principale
    path = filedialog.askdirectory(title="Seleziona la porcoddio di cartella di destinazione")
    path_folder = os.path.join(path, foldname)
    os.mkdir(path_folder)
    for key in keylist:
        for vel in vellist:
            filename = f"{keylist[key]}_{vel}velocity.wav"
            filename_path = os.path.join(path_folder,filename)
            autorec(
                filename_path, 
                key, 
                vel,
                channels,
                port,
                samplerate,
                blocksize,
                silence_threshold,
                silence_duration)   