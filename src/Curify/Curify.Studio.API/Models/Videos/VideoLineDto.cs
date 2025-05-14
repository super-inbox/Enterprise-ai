namespace Curify.Studio.API.Models.Videos
{
    /// <summary>
    /// DTO representing a single line of text within a video.
    /// Used for displaying lines in the video editing interface.
    /// </summary>
    public class VideoLineDto
    {
        /// <summary>
        /// The unique identifier for the video line.
        /// </summary>
        public int LineId { get; set; }

        /// <summary>
        /// The start time of the line in seconds.
        /// </summary>
        public decimal StartTime { get; set; }

        /// <summary>
        /// The end time of the line in seconds.
        /// </summary>
        public decimal EndTime { get; set; }

        /// <summary>
        /// The initial transcribed text of the original audio line.
        /// </summary>
        public string OriginalText { get; set; } = string.Empty;

        /// <summary>
        /// The user's edited version of the original text (if any).
        /// </summary>
        public string? UserEditedOriginalText { get; set; } // Nullable

        /// <summary>
        /// The result of the initial automatic translation for the line.
        /// </summary>
        public string? InitialTranslatedText { get; set; } // Nullable

        /// <summary>
        /// The user's edited version of the translated text (if any).
        /// </summary>
        public string? UserEditedTranslatedText { get; set; } // Nullable
    }
}