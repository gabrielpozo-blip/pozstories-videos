import os,sys,subprocess,numpy as np,sherpa_onnx as so
D=os.path.dirname(os.path.abspath(__file__))+'/../voice/sherpa-onnx-whisper-base.en/base.en-'; r=so.OfflineRecognizer.from_whisper(encoder=D+'encoder.int8.onnx',decoder=D+'decoder.int8.onnx',tokens=D+'tokens.txt',num_threads=2)
x=np.frombuffer(subprocess.run(['ffmpeg','-loglevel','error','-i',sys.argv[1],'-ac','1','-ar','16000','-f','f32le','-'],stdout=subprocess.PIPE).stdout,dtype=np.float32)
for a in range(0,len(x),16000*14):
    z=r.create_stream(); z.accept_waveform(16000,x[a:a+16000*14]); r.decode_stream(z); print(a//16000,z.result.text)
