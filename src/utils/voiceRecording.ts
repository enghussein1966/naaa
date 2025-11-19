// Utility functions for voice recording in the AI chat

/**
 * Check if the browser supports media recording
 */
export const isMediaRecordingSupported = (): boolean => {
  return !!(navigator.mediaDevices && navigator.mediaDevices.getUserMedia);
};

/**
 * Get microphone access
 */
export const getMicrophoneAccess = async (): Promise<MediaStream | null> => {
  try {
    const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
    return stream;
  } catch (error) {
    console.error('Error accessing microphone:', error);
    return null;
  }
};

/**
 * Record audio from microphone
 */
export class AudioRecorder {
  private mediaRecorder: MediaRecorder | null = null;
  private audioChunks: Blob[] = [];
  private stream: MediaStream | null = null;
  private onRecordingComplete: ((blob: Blob) => void) | null = null;
  private onRecordingError: ((error: Error) => void) | null = null;

  /**
   * Start recording audio
   */
  public async startRecording(
    onRecordingComplete: (blob: Blob) => void,
    onRecordingError: (error: Error) => void
  ): Promise<boolean> {
    try {
      this.onRecordingComplete = onRecordingComplete;
      this.onRecordingError = onRecordingError;

      // Get microphone access
      this.stream = await getMicrophoneAccess();
      if (!this.stream) {
        throw new Error('Unable to access microphone');
      }

      // Create media recorder
      this.mediaRecorder = new MediaRecorder(this.stream);
      this.audioChunks = [];

      // Set up event listeners
      this.mediaRecorder.ondataavailable = (event) => {
        if (event.data.size > 0) {
          this.audioChunks.push(event.data);
        }
      };

      this.mediaRecorder.onstop = () => {
        const audioBlob = new Blob(this.audioChunks, { type: 'audio/webm' });
        if (this.onRecordingComplete) {
          this.onRecordingComplete(audioBlob);
        }
        this.cleanup();
      };

      this.mediaRecorder.onerror = (event) => {
        const error = new Error(`Recording error: ${event.error}`);
        if (this.onRecordingError) {
          this.onRecordingError(error);
        }
        this.cleanup();
      };

      // Start recording
      this.mediaRecorder.start();
      return true;
    } catch (error) {
      console.error('Error starting recording:', error);
      if (this.onRecordingError) {
        this.onRecordingError(error as Error);
      }
      this.cleanup();
      return false;
    }
  }

  /**
   * Stop recording audio
   */
  public stopRecording(): void {
    if (this.mediaRecorder && this.mediaRecorder.state !== 'inactive') {
      this.mediaRecorder.stop();
    }
  }

  /**
   * Cleanup resources
   */
  private cleanup(): void {
    if (this.stream) {
      this.stream.getTracks().forEach(track => track.stop());
      this.stream = null;
    }
    this.mediaRecorder = null;
    this.audioChunks = [];
  }

  /**
   * Check if currently recording
   */
  public isRecording(): boolean {
    return this.mediaRecorder?.state === 'recording';
  }
}