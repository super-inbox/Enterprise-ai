using AutoMapper;
using Curify.Studio.API.Infrastructure.Repository;
using Curify.Studio.API.Models.User;
using Curify.Studio.API.Models.User.Credits;
using Microsoft.AspNetCore.Authorization;
using Microsoft.AspNetCore.Mvc;
using System.Threading.Tasks;
using System.Globalization;
using System.Security.Claims;
using Curify.Studio.API.Entities; // Needed for Transaction entity
using Curify.Studio.API.Entities.Enum; // Needed for TransactionType
using Stripe; // Needed for Stripe objects
using Curify.Studio.API.Services; // Needed for StripeService

namespace Curify.Studio.API.Controllers
{
    [Route("api/users/{userId}")]
    [ApiController]
    [Authorize] // Require authentication to access user endpoints
    public class UserController : ControllerBase
    {
        private readonly IRepositoryWrapper _repositoryWrapper;
        private readonly IMapper _mapper;
        private readonly StripeService _stripeService; // Inject the Stripe Service
        // Inject services for credit management, payment processing, etc. if needed
        // private readonly ICreditService _creditService;

        public UserController(
            IRepositoryWrapper repositoryWrapper,
            IMapper mapper,
            StripeService stripeService // Inject the Stripe Service
            //ICreditService creditService
            )
        {
            _repositoryWrapper = repositoryWrapper;
            _mapper = mapper;
            _stripeService = stripeService;
            //_creditService = creditService;
        }

        /// <summary>
        /// Gets the profile information for a specific user.
        /// </summary>
        /// <param name="userId">The ID of the user.</param>
        /// <returns>The user's profile details.</returns>
        [HttpGet(Name = nameof(GetUserProfile))]
        public async Task<IActionResult> GetUserProfile([FromRoute] string userId)
        {
             // Get the authenticated user's ID from the token
            int authenticatedUserId = int.Parse(User.FindFirst(ClaimTypes.NameIdentifier)?.Value ?? "0");

            // Parse userId from string route parameter to int
            if (!int.TryParse(userId, out int userIdInt))
            {
                return BadRequest("Invalid user ID format.");
            }

             // Verify the authenticated user is accessing their own profile
            if (authenticatedUserId != userIdInt)
            {
                return Forbid(); // 403 Forbidden
            }


            // Find the user by ID
            var user = await _repositoryWrapper.Users.GetUserByIdAsync(userIdInt);
            if (user == null)
            {
                return NotFound("User not found."); // 404 Not Found
            }

            // Map the User entity to the UserProfileDto
            var userProfileDto = _mapper.Map<UserProfileDto>(user);

            return Ok(userProfileDto); // 200 OK with user profile details
        }

        /// <summary>
        /// Updates the profile information for a specific user.
        /// </summary>
        /// <param name="userId">The ID of the user.</param>
        /// <param name="request">The update request details.</param>
        /// <returns>Indicates successful update.</returns>
        [HttpPut]
        public async Task<IActionResult> UpdateUserProfile([FromRoute] string userId, [FromBody] UpdateUserProfileRequest request)
        {
             // Get the authenticated user's ID from the token
            int authenticatedUserId = int.Parse(User.FindFirst(ClaimTypes.NameIdentifier)?.Value ?? "0");

            // Parse userId from string route parameter to int
            if (!int.TryParse(userId, out int userIdInt))
            {
                return BadRequest("Invalid user ID format.");
            }

             // Verify the authenticated user is updating their own profile
            if (authenticatedUserId != userIdInt)
            {
                return Forbid(); // 403 Forbidden
            }

            // Find the user by ID
            var user = await _repositoryWrapper.Users.GetUserByIdAsync(userIdInt);
            if (user == null)
            {
                return NotFound("User not found."); // 404 Not Found
            }

            // Apply updates from the DTO to the entity
            // Ensure your AutoMapper profile for UpdateUserProfileRequest -> User handles only allowed fields
            _mapper.Map(request, user);

            user.UpdatedAt = DateTime.UtcNow; // Update the timestamp

            // Mark the user entity as modified if necessary (EF Core might track automatically after fetching)
            // _repositoryWrapper.Users.Update(user); // Uncomment if needed based on your repository

            await _repositoryWrapper.SaveAsync(); // Save changes to the database

            return NoContent(); // 204 No Content indicates successful update
        }

        /// <summary>
        /// Initiates a credit recharge transaction for the user by creating a Stripe Payment Intent.
        /// </summary>
        /// <param name="userId">The ID of the user.</param>
        /// <param name="request">The credit recharge request details (Amount and Currency). Frontend handles Payment Method.</param>
        /// <returns>Returns the Stripe Payment Intent Client Secret for frontend confirmation.</returns>
        [HttpPost("credits/recharge")]
        public async Task<IActionResult> InitiateCreditRecharge([FromRoute] string userId, [FromBody] RechargeRequest request)
        {
             // Get the authenticated user's ID from the token
            int authenticatedUserId = int.Parse(User.FindFirst(ClaimTypes.NameIdentifier)?.Value ?? "0");

            // Parse userId from string route parameter to int
            if (!int.TryParse(userId, out int userIdInt))
            {
                return BadRequest("Invalid user ID format.");
            }

             // Verify the authenticated user is initiating recharge for themselves
            if (authenticatedUserId != userIdInt)
            {
                return Forbid(); // 403 Forbidden
            }

            // Basic validation handled by ApiController and data annotations on DTO

            // Find the user to ensure they exist
            var user = await _repositoryWrapper.Users.GetUserByIdAsync(userIdInt);
            if (user == null)
            {
                return NotFound("User not found."); // 404 Not Found
            }

            // --- Stripe Payment Intent Creation ---
            try
            {
                // Amount in the smallest currency unit (e.g., cents for USD).
                // Ensure you multiply the requested amount by 100 for most currencies.
                long amountInSmallestUnit = (long)(request.Amount * 100);

                var options = new PaymentIntentCreateOptions
                {
                    Amount = amountInSmallestUnit,
                    Currency = request.Currency.ToLower(), // Stripe expects lowercase currency codes
                    // Add metadata to link the Payment Intent to your user and planned transaction
                    Metadata = new Dictionary<string, string>
                    {
                        { "userId", userIdInt.ToString() },
                        // You could add a unique order/transaction ID here too
                    },
                    // You might need to specify payment_method_types based on your frontend setup
                    // e.g., PaymentMethodTypes = new List<string> { "card" },
                };

                // Create the Payment Intent on Stripe's server
                var service = _stripeService.PaymentIntents;
                var paymentIntent = await service.CreateAsync(options);

                // --- Record Initial Transaction in your DB ---
                // Record a pending transaction before the payment is finalized by Stripe webhook
                 var transaction = _mapper.Map<Transaction>(request); // Map amount, currency from request
                 transaction.UserId = userIdInt;
                 transaction.TransactionType = TransactionType.CreditPurchase; // Set type
                 transaction.TransactionDate = DateTime.UtcNow;
                 transaction.Description = $"Credit Recharge (Pending) - Stripe Intent: {paymentIntent.Id}"; // Link to Stripe ID
                 transaction.VideoId = null; // Not linked to a specific video
                 transaction.CreatedAt = DateTime.UtcNow;
                 transaction.UpdatedAt = DateTime.UtcNow;
                 // Add a field to Transaction entity to store Stripe Payment Intent ID if you need to look it up
                 // transaction.StripePaymentIntentId = paymentIntent.Id; // Requires this property on Transaction entity
                 // Add a field to Transaction entity to store initial status, e.g., "pending"
                 // transaction.Status = "pending"; // Requires this property on Transaction entity

                 // Assuming you have a Transaction repository accessible via RepositoryWrapper
                _repositoryWrapper.Transactions.Create(transaction); // Uncomment if needed
                await _repositoryWrapper.SaveAsync(); // Save the pending transaction

                // Return the Client Secret to the frontend for confirming the payment
                return Ok(new { clientSecret = paymentIntent.ClientSecret, paymentIntentId = paymentIntent.Id });
            }
            catch (StripeException ex)
            {
                // Log the Stripe error
                // _logger.LogError(ex, $"Stripe error creating Payment Intent for user {userIdInt}: {ex.Message}");
                return BadRequest($"Payment initiation failed: {ex.Message}"); // Return a user-friendly error
            }
            catch (Exception ex)
            {
                // Log other unexpected errors
                // _logger.LogError(ex, $"An unexpected error occurred initiating payment for user {userIdInt}");
                 return StatusCode(500, "An internal error occurred during payment initiation."); // 500 Internal Server Error
            }
        }

        // Add other user-related endpoints as needed
    }
}