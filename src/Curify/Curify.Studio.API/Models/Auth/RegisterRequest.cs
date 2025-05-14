using System.ComponentModel.DataAnnotations;

namespace Curify.Studio.API.Models.Auth
{
    /// <summary>
    /// DTO for requesting user registration with email and password.
    /// </summary>
    public class RegisterRequest
    {
        /// <summary>
        /// The user's email address.
        /// </summary>
        [Required(ErrorMessage = "Email is required.")]
        [EmailAddress(ErrorMessage = "Invalid email format.")]
        [StringLength(255, ErrorMessage = "Email cannot exceed 255 characters.")]
        public string Email { get; set; } = string.Empty;

        /// <summary>
        /// The user's chosen password.
        /// </summary>
        [Required(ErrorMessage = "Password is required.")]
        [StringLength(100, MinimumLength = 6, ErrorMessage = "Password must be at least 6 characters long.")] // Example length
        [DataType(DataType.Password)]
        public string Password { get; set; } = string.Empty;

        /// <summary>
        /// The user's chosen username.
        /// </summary>
        [Required(ErrorMessage = "Username is required.")]
        [StringLength(50, ErrorMessage = "Username cannot exceed 50 characters.")]
        public string Username { get; set; } = string.Empty;

        // You might add a confirmation password field here if you require it in the registration form
        // [Compare("Password", ErrorMessage = "Passwords do not match.")]
        // public string ConfirmPassword { get; set; }
    }
}