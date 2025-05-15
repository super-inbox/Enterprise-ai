using System.ComponentModel.DataAnnotations;

namespace Curify.Studio.API.Models.Videos
{
    /// <summary>
    /// DTO for requesting updates to video metadata (e.g., name, description).
    /// </summary>
    public class VideoUpdateDto
    {
        /// <summary>
        /// The updated name for the video (optional).
        /// </summary>
        [StringLength(255, ErrorMessage = "Video name cannot exceed 255 characters.")]
        public string? VideoName { get; set; }

        /// <summary>
        /// The updated description for the video (optional).
        /// </summary>
        [StringLength(500, ErrorMessage = "Description cannot exceed 500 characters.")]
        public string? Description { get; set; }

        // IMPORTANT: Do NOT include sensitive or system-managed fields here
        // like Status, FilePath, UserId, CreditsCost, UploadTimestamp, etc.
        // The user should only be able to update specific metadata fields.
    }
}