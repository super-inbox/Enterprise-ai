using AutoMapper;
using Curify.Studio.API.Infrastructure.Repository;
using Curify.Studio.API.Models.User;
using Curify.Studio.API.Models.User.Credits;
using Microsoft.AspNetCore.Authorization; // Assuming you will add authorization
using Microsoft.AspNetCore.Mvc;
using System.Threading.Tasks; // For Task
using System.Globalization; // Needed for int parsing
using Curify.Studio.API.Entities; // Needed for the Transaction entity

namespace Curify.Studio.API.Controllers
{
    [Route("api/users/{userId}")]
    [ApiController]
    // [Authorize] // Require authentication to access user endpoints
    public class UserController : ControllerBase
    {
        private readonly IRepositoryWrapper _repositoryWrapper;
        private readonly IMapper _mapper;
        // Inject services for credit management, payment processing, etc. if needed
        // private readonly ICreditService _creditService;
        // private readonly IPaymentService _paymentService;


        public UserController(
            IRepositoryWrapper repositoryWrapper,
            IMapper mapper
            //ICreditService creditService,
            //IPaymentService paymentService
            )
        {
            _repositoryWrapper = repositoryWrapper;
            _mapper = mapper;
            //_creditService = creditService;
            //_paymentService = paymentService;
        }

        /// <summary>
        /// Gets the profile information for a specific user.
        /// </summary>
        /// <param name="userId">The ID of the user.</param>
        /// <returns>The user's profile details.</returns>
        [HttpGet(Name = nameof(GetUserProfile))]
        public async Task<IActionResult> GetUserProfile([FromRoute] string userId)
        {
            // Optional: Verify the authenticated user ID matches the userId in the route
            // int authenticatedUserId = GetAuthenticatedUserId(); // Implement a helper to get user ID from token
            // if (authenticatedUserId != userIdInt) { return Forbid(); } // 403 Forbidden

            // Parse userId from string route parameter to int
            if (!int.TryParse(userId, out int userIdInt))
            {
                return BadRequest("Invalid user ID format.");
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
             // Optional: Verify the authenticated user ID matches the userId in the route
            // int authenticatedUserId = GetAuthenticatedUserId(); // Implement a helper to get user ID from token
            // if (authenticatedUserId != userIdInt) { return Forbid(); } // 403 Forbidden

            // Parse userId from string route parameter to int
            if (!int.TryParse(userId, out int userIdInt))
            {
                return BadRequest("Invalid user ID format.");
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
            _repositoryWrapper.Users.Update(user);

            await _repositoryWrapper.SaveAsync(); // Save changes to the database

            return NoContent(); // 204 No Content indicates successful update
        }

        /// <summary>
        /// Initiates a credit recharge transaction for the user.
        /// </summary>
        /// <param name="userId">The ID of the user.</param>
        /// <param name="request">The credit recharge request details.</param>
        /// <returns>Status of the recharge initiation.</returns>
        [HttpPost("credits/recharge")] // Specific route for credit recharge
        public async Task<IActionResult> InitiateCreditRecharge([FromRoute] string userId, [FromBody] RechargeRequest request)
        {
             // Optional: Verify the authenticated user ID matches the userId in the route
            // int authenticatedUserId = GetAuthenticatedUserId(); // Implement a helper to get user ID from token
            // if (authenticatedUserId != userIdInt) { return Forbid(); } // 403 Forbidden

            // Basic validation handled by ApiController and data annotations on DTO

            // Parse userId from string route parameter to int
            if (!int.TryParse(userId, out int userIdInt))
            {
                return BadRequest("Invalid user ID format.");
            }

            // Find the user to ensure they exist
            var user = await _repositoryWrapper.Users.GetUserByIdAsync(userIdInt);
            if (user == null)
            {
                return NotFound("User not found."); // 404 Not Found
            }

            // --- Payment Processing Logic ---
            // This is where you would integrate with a payment gateway (e.g., Stripe, PayPal).
            // The request DTO might contain payment method details or a payment intent ID.
            // You would call your payment processing service here.

            // Example (Conceptual):
            // var paymentResult = await _paymentService.ProcessPaymentAsync(userIdInt, request);

            // If payment processing is successful:
            // 1. Record the transaction in the database.
            // 2. Update the user's credit balance.

            // Example Transaction Creation (using AutoMapper if configured or manually)
             var transaction = _mapper.Map<Transaction>(request);
             transaction.UserId = userIdInt;
             transaction.CreatedAt = DateTime.UtcNow;
             transaction.UpdatedAt = DateTime.UtcNow;


            // Example Credit Update (Assuming successful payment)
            // user.CurrentCredits += request.Amount; // Add credits to user balance


            // Add the transaction and update the user in the repository
            // _repositoryWrapper.Transactions.Create(transaction); // Requires a Transaction repository
            // _repositoryWrapper.Users.Update(user); // Ensure user update is tracked

            // await _repositoryWrapper.SaveAsync(); // Save transaction and user update

            // Return a response indicating the status of the recharge initiation
            // This might include a payment intent client secret for client-side confirmation,
            // a confirmation URL, or just a success message.

             return StatusCode(501, "Credit Recharge endpoint needs payment processing and transaction logic implementation.");

            // Example success response (adjust based on your payment flow)
            // return Ok(new { Message = "Credit recharge initiated successfully." });

        }

        // Add other user-related endpoints as needed (e.g., get transaction history, manage subscriptions)
    }
}