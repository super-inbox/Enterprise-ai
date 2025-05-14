using System.ComponentModel.DataAnnotations;

namespace Curify.Studio.API.Models.Auth
{
    /// <summary>
    /// DTO for requesting user login with email and password.
    /// </summary>
    public class LoginRequest
    {
        /// <summary>
        /// The user's email address.
        /// </summary>
        [Required(ErrorMessage = "Email is required.")]
        [EmailAddress(ErrorMessage = "Invalid email format.")]
        public string Email { get; set; } = string.Empty;

        /// <summary>
        /// The user's password.
        /// </summary>
        [Required(ErrorMessage = "Password is required.")]
        [DataType(DataType.Password)]
        public string Password { get; set; } = string.Empty;
    }
}