import React, { useState, useRef, useEffect, useCallback } from 'react';
import { Button } from '@/components/ui/button';
import {
  Mic,
  Pause,
  Play,
  Square,
  Loader2,
  MicOff
} from 'lucide-react';
import { AudioRecorder, isMediaRecordingSupported } from '@/utils/voiceRecording';

interface VoiceRecorderProps {
  onRecordingComplete: (audioBlob: Blob) => void;
  onCancel: () => void;
}

const VoiceRecorder: React.FC<VoiceRecorderProps> = ({
  onRecordingComplete,
  onCancel
}) => {
  const [isRecording, setIsRecording] = useState(false);
  const [isPaused, setIsPaused] = useState(false);
  const [recordingTime, setRecordingTime] = useState(0);
  const [isSupported, setIsSupported] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const [audioLevel, setAudioLevel] = useState(0); // مؤشر قوة الصوت
  const [waveform, setWaveform] = useState<number[]>([]); // شكل موجي بسيط

  const recorderRef = useRef<AudioRecorder | null>(null);
  const intervalRef = useRef<NodeJS.Timeout | null>(null);
  const levelRef = useRef<AnalyserNode | null>(null);
  const audioContextRef = useRef<AudioContext | null>(null);

  // ----------------------------------------------------------------------
  // التهيئة
  // ----------------------------------------------------------------------
  useEffect(() => {
    setIsSupported(isMediaRecordingSupported());
    recorderRef.current = new AudioRecorder();

    return () => {
      if (intervalRef.current) clearInterval(intervalRef.current);
      recorderRef.current?.stopRecording();
      audioContextRef.current?.close();
    };
  }, []);

  // ----------------------------------------------------------------------
  // تشغيل تحليل مستوى الصوت
  // ----------------------------------------------------------------------
  const startAudioLevelMonitor = useCallback((stream: MediaStream) => {
    audioContextRef.current = new AudioContext();
    const source = audioContextRef.current.createMediaStreamSource(stream);
    const analyser = audioContextRef.current.createAnalyser();

    analyser.minDecibels = -90;
    analyser.maxDecibels = -10;
    analyser.smoothingTimeConstant = 0.85;

    source.connect(analyser);
    levelRef.current = analyser;

    const dataArray = new Uint8Array(analyser.frequencyBinCount);

    const tick = () => {
      analyser.getByteFrequencyData(dataArray);

      const avg = dataArray.reduce((a, b) => a + b, 0) / dataArray.length;
      const level = Math.min(100, Math.max(0, avg / 2));

      setAudioLevel(level);
      setWaveform((prev) => [...prev.slice(-30), level]);

      requestAnimationFrame(tick);
    };

    tick();
  }, []);

  // ----------------------------------------------------------------------
  // بدء التسجيل
  // ----------------------------------------------------------------------
  const startRecording = async () => {
    setError(null);
    setRecordingTime(0);
    setWaveform([]);

    try {
      const success = await recorderRef.current?.startRecording(
        (blob) => {
          const audioFile = new File([blob], `recording-${Date.now()}.webm`, {
            type: 'audio/webm'
          });
          onRecordingComplete(audioFile);
        },
        (err) => setError(`خطأ في التسجيل: ${err.message}`)
      );

      if (!success) {
        setError('فشل في بدء التسجيل');
        return;
      }

      const stream = recorderRef.current?.getStream();
      if (stream) startAudioLevelMonitor(stream);

      setIsRecording(true);

      if (intervalRef.current) clearInterval(intervalRef.current);
      intervalRef.current = setInterval(
        () => setRecordingTime((t) => t + 1),
        1000
      );
    } catch (err: any) {
      setError('المتصفح رفض إذن المايكروفون');
    }
  };

  // ----------------------------------------------------------------------
  // إيقاف التسجيل نهائياً
  // ----------------------------------------------------------------------
  const stopRecording = () => {
    recorderRef.current?.stopRecording();
    setIsRecording(false);
    setIsPaused(false);

    clearInterval(intervalRef.current!);
  };

  // ----------------------------------------------------------------------
  // إيقاف مؤقت
  // ----------------------------------------------------------------------
  const pauseRecording = () => {
    recorderRef.current?.pauseRecording();
    setIsPaused(true);
  };

  // ----------------------------------------------------------------------
  // استئناف
  // ----------------------------------------------------------------------
  const resumeRecording = () => {
    recorderRef.current?.resumeRecording();
    setIsPaused(false);
  };

  // ----------------------------------------------------------------------
  // تنسيق الوقت
  // ----------------------------------------------------------------------
  const formatTime = (seconds: number) => {
    const m = String(Math.floor(seconds / 60)).padStart(2, '0');
    const s = String(seconds % 60).padStart(2, '0');
    return `${m}:${s}`;
  };

  // ----------------------------------------------------------------------
  // العرض
  // ----------------------------------------------------------------------
  if (!isSupported) {
    return (
      <div className="p-4 bg-red-50 rounded-lg border border-red-200">
        <p className="text-red-800 text-sm">
          متصفحك لا يدعم تسجيل الصوت.
        </p>
      </div>
    );
  }

  return (
    <div className="p-4 bg-white rounded-lg border shadow-sm space-y-4">

      {/* العنوان */}
      <div className="flex items-center justify-between">
        <h3 className="font-bold text-gray-700 flex items-center">
          <Mic className="h-4 w-4 ml-2" />
          تسجيل صوتي
        </h3>
      </div>

      {/* الأخطاء */}
      {error && (
        <div className="p-2 bg-red-50 border text-red-700 rounded">
          {error}
        </div>
      )}

      {/* المستوى الصوتي */}
      {isRecording && (
        <div className="h-2 bg-gray-200 rounded-full overflow-hidden">
          <div
            className="h-full bg-red-500 transition-all duration-100"
            style={{ width: `${audioLevel}%` }}
          ></div>
        </div>
      )}

      {/* الموجة الصوتية */}
      {isRecording && (
        <div className="flex items-end h-12 space-x-1">
          {waveform.map((h, i) => (
            <div
              key={i}
              className="w-1 bg-blue-500 rounded"
              style={{ height: `${h * 0.5}px` }}
            ></div>
          ))}
        </div>
      )}

      {/* الأزرار */}
      <div className="flex items-center justify-between">

        <div className="flex items-center space-x-3">

          {!isRecording && (
            <Button variant="outline" size="icon" onClick={startRecording}>
              <Mic className="h-4 w-4" />
            </Button>
          )}

          {isRecording && (
            <>
              <Button variant="outline" size="icon" onClick={stopRecording}>
                <Square className="h-4 w-4" />
              </Button>

              {!isPaused ? (
                <Button variant="outline" size="icon" onClick={pauseRecording}>
                  <Pause className="h-4 w-4" />
                </Button>
              ) : (
                <Button variant="outline" size="icon" onClick={resumeRecording}>
                  <Play className="h-4 w-4" />
                </Button>
              )}
            </>
          )}

          {isRecording && (
            <span className="font-mono text-sm">{formatTime(recordingTime)}</span>
          )}

        </div>

        <div className="flex items-center space-x-2">
          <Button variant="outline" size="sm" onClick={onCancel}>
            إلغاء
          </Button>

          {isRecording && (
            <Button
              variant="default"
              size="sm"
              className="bg-green-600 hover:bg-green-700"
              onClick={stopRecording}
            >
              إرسال
            </Button>
          )}
        </div>
      </div>

    </div>
  );
};

export default VoiceRecorder;
