using System.ComponentModel.DataAnnotations;

namespace Curify.Studio.API.Models.Videos
{
    /// <summary>
    /// DTO for a single line update when editing video text.
    /// Used in the request body for the PUT /api/videos/{videoId}/lines endpoint.
    /// </summary>
    public class LineUpdateDto
    {
        /// <summary>
        /// The unique identifier of the line to update.
        /// </summary>
        [Required]
        public int LineId { get; set; }

        /// <summary>
        /// The type of text being updated ("original" or "translated").
        /// </summary>
        [Required]
        [StringLength(10, MinimumLength = 8)] // enforce "original" or "translated" roughly
        public string TextType { get; set; } = string.Empty;

        /// <summary>
        /// The new content for the specified text type.
        /// </summary>
        [Required] // Text content is required, even if empty string to clear previous edit
        public string TextContent { get; set; } = string.Empty;
    }
}