const request = {
    file: 'file',
    target_language: 'zh'
};

const success = {
    "video_id": 123,
    "message": "Video uploaded successfully. Processing started."
};

const error = {
    "message": "Invalid file format or missing parameters."
};

export default { request, success, error };