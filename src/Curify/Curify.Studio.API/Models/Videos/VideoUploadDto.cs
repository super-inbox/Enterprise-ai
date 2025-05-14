using Curify.Studio.API.Entities.Enum; // Assuming VideoStatus is used

namespace Curify.Studio.API.Models.Videos
{
    /// <summary>
    /// DTO for the response after a video has been successfully uploaded.
    /// Provides basic information about the newly created video entry.
    /// </summary>
    public class VideoUploadDto
    {
        /// <summary>
        /// The unique identifier for the video.
        /// </summary>
        public int VideoId { get; set; }

        /// <summary>
        /// The original name of the uploaded file.
        /// </summary>
        public string OriginalFilename { get; set; } = string.Empty;

        /// <summary>
        /// The initial status of the video after upload.
        /// </summary>
        public VideoStatus Status { get; set; }

        /// <summary>
        /// The timestamp when the video entry was created.
        /// </summary>
        public DateTime CreatedAt { get; set; }

        // Add other properties you want to return after upload if needed
        // public string OriginalLanguage { get; set; }
    }
}