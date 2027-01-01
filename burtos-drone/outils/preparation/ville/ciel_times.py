"""Efface du ciel de Times Square la trace bleue d'un jouet lumineux (après times_burtos.py) : python3 ciel_times.py"""
import os, cv2, numpy as np
F = os.path.dirname(os.path.abspath(__file__)) + '/../../../assets/ville/times.jpg'
s = cv2.imread(F); m = np.zeros(s.shape[:2], np.uint8); z = s[700:840, 3680:3760].astype(int)
m[700:840, 3680:3760] = cv2.dilate((((z[..., 0] - z[..., 2]) > 18) & ((z[..., 0] - z[..., 1]) > 18)).astype(np.uint8), np.ones((17, 17), np.uint8))
if m.any():                                                    # le ciel d'à côté, avec son grain, recouvre la trace
    al = np.clip(cv2.GaussianBlur(m.astype(np.float32), (0, 0), 4)[..., None] * 1.6, 0, 1)
    cv2.imwrite(F, (s * (1 - al) + np.roll(s, -46, axis=1) * al).round().astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 92])
