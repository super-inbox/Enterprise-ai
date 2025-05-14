namespace Curify.Studio.API.Models.Auth
{
    /// <summary>
    /// DTO for the response after successful user authentication (login or registration).
    /// </summary>
    public class AuthResponse
    {
        /// <summary>
        /// The unique identifier of the authenticated user.
        /// </summary>
        public int UserId { get; set; }

        /// <summary>
        /// The user's username.
        /// </summary>
        public string Username { get; set; } = string.Empty;

        /// <summary>
        /// The user's email address.
        /// </summary>
        public string Email { get; set; } = string.Empty;

        /// <summary>
        /// The authentication token (e.g., JWT) to be used for subsequent API calls.
        /// </summary>
        public string Token { get; set; } = string.Empty;

        /// <summary>
        /// The type of account (e.g., PayAsYouGo, Subscription).
        /// </summary>
        // Assuming you want to return the account type in the response
        // You'll need to map the Entities.Enums.AccountType to a suitable type for the DTO,
        // perhaps a string representation or an enum defined in the DTOs.
        // For simplicity, using a string here.
        public string AccountType { get; set; } = string.Empty;

        // Add any other user-specific information you want to return after authentication
        // public decimal CurrentCredits { get; set; } // If applicable and safe to expose
        // public DateTime TokenExpiration { get; set; } // If your token has an expiry
    }
}