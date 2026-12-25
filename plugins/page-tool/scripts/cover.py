"""Make a 9:16 cover image from a video frame. Usage: cover.py <video> <out.jpg> [t]"""
import sys, subprocess
def run(video, out, t="1.0"):
    vf="crop='min(iw,ih*9/16)':'min(ih,iw*16/9)',scale=1080:1920"
    subprocess.run(["ffmpeg","-v","error","-y","-ss",str(t),"-i",video,"-vf",vf,"-frames:v","1","-q:v","3",out],check=True)
    print("wrote",out)
if __name__=="__main__": run(sys.argv[1],sys.argv[2], sys.argv[3] if len(sys.argv)>3 else "1.0")
