using System.ComponentModel.DataAnnotations;

namespace Curify.Studio.API.Models.User
{
    /// <summary>
    /// DTO for requesting updates to a user's profile information.
    /// </summary>
    public class UpdateUserProfileRequest
    {
        /// <summary>
        /// The updated username for the user.
        /// </summary>
        [StringLength(50, ErrorMessage = "Username cannot exceed 50 characters.")]
        // Make nullable if username update is optional, or add Required if mandatory
        public string? Username { get; set; }

        // Add other profile fields the user is allowed to update
        // e.g., public string? NewPassword { get; set; } (requires separate handling for security)
        // Note: Changing email usually involves verification and a separate process.
    }
}