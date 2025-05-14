using Curify.Studio.API.Entities.Enum; // Assuming AccountType is used

namespace Curify.Studio.API.Models.User
{
    /// <summary>
    /// DTO for retrieving a user's profile information.
    /// </summary>
    public class UserProfileDto
    {
        /// <summary>
        /// The unique identifier for the user.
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
        /// The type of account (PayAsYouGo or Subscription).
        /// </summary>
        public AccountType AccountType { get; set; }

        /// <summary>
        /// The remaining credit points for pay-as-you-go users.
        /// This will be 0 or irrelevant for subscription users depending on model.
        /// </summary>
        public decimal CurrentCredits { get; set; }

        // You could add subscription details here if the user is subscribed
        // public int? SubscriptionPlanId { get; set; }
        // public string? SubscriptionPlanName { get; set; }
        // public DateTime? SubscriptionEndDate { get; set; }

        // Add any other profile details you want to expose
    }
}