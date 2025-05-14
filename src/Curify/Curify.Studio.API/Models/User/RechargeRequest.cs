using System.ComponentModel.DataAnnotations;
using System.ComponentModel.DataAnnotations.Schema;

namespace Curify.Studio.API.Models.User.Credits
{
    /// <summary>
    /// DTO for requesting a credit recharge transaction.
    /// </summary>
    public class RechargeRequest
    {
        /// <summary>
        /// The amount of credits the user wishes to purchase.
        /// </summary>
        [Required(ErrorMessage = "Recharge amount is required.")]
        [Range(0.01, double.MaxValue, ErrorMessage = "Amount must be positive.")] // Ensure a positive amount
        [Column(TypeName = "decimal(18, 2)")] // Match database type if necessary, though DTO doesn't strictly require it
        public decimal Amount { get; set; }

        /// <summary>
        /// The currency of the payment (e.g., "USD").
        /// </summary>
        [Required(ErrorMessage = "Currency is required.")]
        [StringLength(3, MinimumLength = 3, ErrorMessage = "Currency code must be 3 characters long.")]
        public string Currency { get; set; } = string.Empty;

        // Add fields for payment processing, e.g.:
        // public string PaymentMethodId { get; set; } // ID from a payment gateway
        // public string PaymentIntentClientSecret { get; set; } // For client-side payment confirmation
        // public int? PaymentGatewayId { get; set; } // Foreign key to a PaymentGateways table
    }
}