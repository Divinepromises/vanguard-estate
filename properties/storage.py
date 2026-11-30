import os
from cloudinary_storage.storage import MediaCloudinaryStorage, VideoMediaCloudinaryStorage


class PropertyMediaStorage(MediaCloudinaryStorage):
    VIDEO_EXTENSIONS = {'.mp4', '.mov', '.avi', '.mkv', '.webm'}

    def _save(self, name, content):
        ext = os.path.splitext(name)[1].lower()
        if ext in self.VIDEO_EXTENSIONS:
            video_storage = VideoMediaCloudinaryStorage()
            return video_storage._save(name, content)
        return super()._save(name, content)