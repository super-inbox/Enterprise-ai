const request = {
    id: 123
};

const success = {
    "video_id": 123,
    "status": "completed",
    "output_video_path": "/path/to/output_video.mp4"
};

const error = {
    "error": "Video not found."
};

export default { request, success, error };