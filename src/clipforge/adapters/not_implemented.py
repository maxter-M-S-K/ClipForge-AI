class IntegrationNotReadyError(RuntimeError):
    pass


class NotImplementedDownloader:
    def download(self, *args, **kwargs):
        raise IntegrationNotReadyError("Video downloader is not integrated yet.")


class NotImplementedASR:
    def transcribe(self, *args, **kwargs):
        raise IntegrationNotReadyError("TinyASR transcription is not integrated yet.")


class NotImplementedAnalyzer:
    def analyze(self, *args, **kwargs):
        raise IntegrationNotReadyError("Qwen clip analysis is not integrated yet.")


class NotImplementedRenderer:
    def render(self, *args, **kwargs):
        raise IntegrationNotReadyError("FFmpeg video rendering is not integrated yet.")
