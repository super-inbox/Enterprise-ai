using AutoMapper;
using Curify.Studio.API.Entities;
using Curify.Studio.API.Infrastructure.Repository;
using Curify.Studio.API.Models.Auth;
using Microsoft.AspNetCore.Mvc;
using System.Threading.Tasks; // For Task
using Microsoft.AspNetCore.Identity; // Assuming you might use ASP.NET Core Identity or similar for password hashing
using Curify.Studio.API.Services; // Placeholder for services like token generation
using Curify.Studio.API.Entities.Enum; // For AccountType

namespace Curify.Studio.API.Controllers
{
    [Route("api/auth")]
    [ApiController]
    public class AuthController : ControllerBase
    {
        private readonly IRepositoryWrapper _repositoryWrapper;
        private readonly IMapper _mapper;
        private readonly IPasswordHasher<User> _passwordHasher; // Assuming you use this or similar
        private readonly ITokenService _tokenService; // Assuming you have a token generation service

        public AuthController(
            IRepositoryWrapper repositoryWrapper,
            IMapper mapper,
            IPasswordHasher<User> passwordHasher, // Inject your password hasher
            ITokenService tokenService) // Inject your token service
        {
            _repositoryWrapper = repositoryWrapper;
            _mapper = mapper;
            _passwordHasher = passwordHasher;
            _tokenService = tokenService;
        }

        /// <summary>
        /// Registers a new user with email and password.
        /// </summary>
        /// <param name="request">The registration request details.</param>
        /// <returns>An authentication response on success.</returns>
        [HttpPost("register")]
        public async Task<IActionResult> Register([FromBody] RegisterRequest request)
        {
            // Basic validation handled by ApiController and data annotations on DTO

            // Check if a user with the same email already exists
            var existingUser = await _repositoryWrapper.Users.GetUserByEmailAsync(request.Email);
            if (existingUser != null)
            {
                return Conflict("A user with this email already exists."); // 409 Conflict
            }

            // Map the DTO to a User entity
            var newUser = _mapper.Map<User>(request);

            // Hash the password
            newUser.PasswordHash = _passwordHasher.HashPassword(newUser, request.Password);

            // Set default values for new user
            newUser.CreatedAt = DateTime.UtcNow;
            newUser.UpdatedAt = DateTime.UtcNow;
            newUser.AccountType = AccountType.PayAsYouGo; // Default account type
            newUser.CurrentCredits = 0; // Or initial free credits if applicable
            newUser.GoogleId = null; // Not a Google login

            // Create the user in the database
            _repositoryWrapper.Users.Create(newUser);
            await _repositoryWrapper.SaveAsync();

            // Generate authentication token
            var token = _tokenService.GenerateToken(newUser); // Assuming token service generates a token

            // Map the created user and token to the authentication response DTO
            var authResponse = _mapper.Map<AuthResponse>(newUser);
            authResponse.Token = token;
            authResponse.AccountType = newUser.AccountType.ToString(); // Map enum to string for DTO

            return Ok(authResponse); // 200 OK with auth response
        }

        /// <summary>
        /// Authenticates a user with email and password.
        /// </summary>
        /// <param name="request">The login request details.</param>
        /// <returns>An authentication response on success.</returns>
        [HttpPost("login")]
        public async Task<IActionResult> Login([FromBody] LoginRequest request)
        {
            // Basic validation handled by ApiController and data annotations on DTO

            // Find the user by email
            var user = await _repositoryWrapper.Users.GetUserByEmailAsync(request.Email);
            if (user == null || user.PasswordHash == null) // Check for null password hash for email login
            {
                return Unauthorized("Invalid credentials."); // 401 Unauthorized
            }

            // Verify the password
            var passwordVerificationResult = _passwordHasher.VerifyHashedPassword(user, user.PasswordHash, request.Password);
            if (passwordVerificationResult == PasswordVerificationResult.Failed)
            {
                return Unauthorized("Invalid credentials."); // 401 Unauthorized
            }

            // Generate authentication token
            var token = _tokenService.GenerateToken(user); // Assuming token service generates a token

            // Map the user and token to the authentication response DTO
            var authResponse = _mapper.Map<AuthResponse>(user);
            authResponse.Token = token;
            authResponse.AccountType = user.AccountType.ToString(); // Map enum to string for DTO


            return Ok(authResponse); // 200 OK with auth response
        }

        /// <summary>
        /// Initiates Google authentication. (Requires frontend redirect and callback handling)
        /// </summary>
        /// <returns>A challenge for Google authentication.</returns>
        [HttpGet("google-login")]
        public IActionResult GoogleLogin()
        {
            // This is a simplified example. Actual Google login involves
            // redirecting the user to Google's authorization endpoint
            // and handling the callback. This endpoint might initiate that redirect.
            // The actual token exchange and user creation/login happens in a callback endpoint.

            // This often involves using ASP.NET Core's Authentication middleware
            // return Challenge(GoogleDefaults.AuthenticationScheme);

             return StatusCode(501, "Google Login endpoint needs full implementation.");
        }

        // Add an endpoint to handle the Google callback if needed
        // [HttpGet("google-callback")]
        // public async Task<IActionResult> GoogleCallback()
        // {
        //     // Handle the callback from Google, exchange code for tokens,
        //     // get user info, find or create user in DB, generate internal token, and return response.
        //      return StatusCode(501, "Google Callback endpoint needs implementation.");
        // }


        /// <summary>
        /// Logs out the currently authenticated user. (Less common for stateless APIs like JWT)
        /// </summary>
        /// <returns>Indicates successful logout.</returns>
        [HttpPost("logout")]
        // [Authorize] // Requires authorization
        public IActionResult Logout()
        {
            // For JWT-based APIs, logout is often handled client-side by discarding the token.
            // If you are implementing token revocation or server-side sessions, logic goes here.

            // Example for token revocation (requires a token blacklisting mechanism)
            // var token = Request.Headers["Authorization"].FirstOrDefault()?.Split(" ").Last();
            // if (token != null) { _tokenService.BlacklistToken(token); }

            return Ok("Logged out successfully."); // 200 OK
        }
    }
}