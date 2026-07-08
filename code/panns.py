import os
import torch
import numpy as np
import librosa
from panns_inference import AudioTagging, SoundEventDetection, labels

def get_class_intervals(framewise_output, class_idx, max_prob, audio_length):
    """Get intervals with dynamic threshold and correct timing."""
    threshold = 0.05 * max_prob
    probs = framewise_output[:, class_idx]
    active = probs > threshold
    changes = np.diff(active.astype(int))
    starts = np.where(changes == 1)[0] + 1
    ends = np.where(changes == -1)[0] + 1

    if active[0]: starts = np.insert(starts, 0, 0)
    if active[-1]: ends = np.append(ends, len(active) - 1)

    frame_rate = framewise_output.shape[0] / audio_length
    return [(s / frame_rate, e / frame_rate) for s, e in zip(starts, ends) if (e - s) / frame_rate > 1.0]


def pann(audio_path, device, k=3):

    if not os.path.exists(audio_path):
        print(f"[ERROR] File '{audio_path}' does not exist.")
        return [], {}

    # Load audio
    audio, _ = librosa.load(audio_path, sr=32000, mono=True)
    audio = audio[None, :]
    audio_length = len(audio[0]) / 32000  # Total duration in seconds

    # Run models
    at = AudioTagging(device=device)
    clipwise_output, _ = at.inference(audio)
    sed = SoundEventDetection(device=device)
    framewise_output = sed.inference(audio)[0]

    # get top k
    sorted_indices = np.argsort(clipwise_output[0])[::-1]
    topK_indices = sorted_indices[:k]
    topK_classes = [(labels[idx], clipwise_output[0][idx]) for idx in topK_indices]

    # get intervals for classes prob >= 0.4
    class_intervals = {}
    for idx in topK_indices:
        prob = clipwise_output[0][idx]
        if prob >= 0.4:
            intervals = get_class_intervals(
                framewise_output,
                idx,
                prob,
                audio_length
            )
            class_intervals[labels[idx]] = intervals
            
    return topK_classes, class_intervals
