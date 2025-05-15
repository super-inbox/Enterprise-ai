using Curify.Studio.API.Entities.Enum; // Assuming VideoStatus and AudioOption are used

namespace Curify.Studio.API.Models.Videos
{
    /// <summary>
    /// DTO for retrieving detailed information about a single video, including its lines.
    /// </summary>
    public class VideoDto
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
        /// The language of the original video.
        /// </summary>
        public string OriginalLanguage { get; set; } = string.Empty;

        /// <summary>
        /// The target language for translation.
        /// </summary>
        public string TargetLanguage { get; set; } = string.Empty;

        /// <summary>
        /// The current processing status of the video.
        /// </summary>
        public VideoStatus Status { get; set; }

        /// <summary>
        /// The duration of the video in minutes.
        /// </summary>
        public decimal DurationMinutes { get; set; }

        /// <summary>
        /// The timestamp when the video was uploaded.
        /// </summary>
        public DateTime UploadTimestamp { get; set; }

        /// <summary>
        /// The selected audio option for the video (original or AI audio).
        /// </summary>
        public AudioOption AudioOption { get; set; }

        /// <summary>
        /// The number of speakers detected or specified for the video.
        /// </summary>
        public int SpeakerCount { get; set; }

        /// <summary>
        /// Indicates whether subtitles were requested for the video.
        /// </summary>
        public bool SubtitlesEnabled { get; set; }

        /// <summary>
        /// The timestamp when the video processing was completed (if applicable).
        /// </summary>
        public DateTime? CompletedAt { get; set; } // Nullable
        public bool IsDeleted { get; set; }
        /// <summary>
        /// A list of the video lines, including original, translated, and edited text.
        /// </summary>
        public List<VideoLineDto> Lines { get; set; } = new List<VideoLineDto>();
    }
}