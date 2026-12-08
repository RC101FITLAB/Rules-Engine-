pose.json (v3.94): run pose_extract.py (ffmpeg, every 6th frame, 12x16 grey, area-averaged) then reduce 2x2 to 6x8 and base64:
s = first frame, e = last frame, m = [frame, picture] every 12 frames for calm/look clips. Wide (scaled) takes are skipped.
Measured on the 62 calm clips: random next clip 8.06 grey levels from the frame she's on (mirrored twin 15.6), closest three 0.45, a clip's own motion 2.86 per 6 frames.
