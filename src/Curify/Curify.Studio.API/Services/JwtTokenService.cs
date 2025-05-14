using Curify.Studio.API.Entities; // Assuming User entity is in Entities folder
using Microsoft.Extensions.Configuration;
using Microsoft.IdentityModel.Tokens;
using System.IdentityModel.Tokens.Jwt;
using System.Security.Claims;
using System.Text;

namespace Curify.Studio.API.Services
{
    /// <summary>
    /// Implementation of ITokenService using JSON Web Tokens (JWT).
    /// </summary>
    public class JwtTokenService : ITokenService
    {
        private readonly IConfiguration _configuration;

        public JwtTokenService(IConfiguration configuration)
        {
            _configuration = configuration;
        }

        /// <summary>
        /// Generates a JWT for the given user.
        /// </summary>
        /// <param name="user">The user entity.</param>
        /// <returns>A signed JWT string.</returns>
        public string GenerateToken(User user)
        {
            // Retrieve JWT configuration from appsettings.json
            // Example structure in appsettings.json:
            // "Jwt": {
            //   "Secret": "YourSuperSecretKeyThatIsLongAndComplex", // IMPORTANT: Store securely, use environment variables in production
            //   "Issuer": "YourApiIssuer",
            //   "Audience": "YourClientAudience",
            //   "ExpirationMinutes": 60
            // }
            var jwtSettings = _configuration.GetSection("Jwt").Get<JwtSettings>(); // Assuming JwtSettings class exists or use direct access

            if (jwtSettings == null || string.IsNullOrEmpty(jwtSettings.Secret) || string.IsNullOrEmpty(jwtSettings.Issuer) || string.IsNullOrEmpty(jwtSettings.Audience))
            {
                // Handle missing or incomplete JWT configuration (e.g., throw exception, log error)
                throw new InvalidOperationException("JWT configuration is missing or incomplete.");
            }


            var key = Encoding.ASCII.GetBytes(jwtSettings.Secret);

            // Define claims to include in the token
            var claims = new List<Claim>
            {
                new Claim(JwtRegisteredClaimNames.Sub, user.UserId.ToString()), // Subject: User ID
                new Claim(JwtRegisteredClaimNames.Jti, Guid.NewGuid().ToString()), // JWT ID
                new Claim(JwtRegisteredClaimNames.Iat, DateTimeOffset.UtcNow.ToUnixTimeSeconds().ToString(), ClaimValueTypes.Integer64), // Issued At
                new Claim(ClaimTypes.NameIdentifier, user.UserId.ToString()), // Standard claim for user ID
                new Claim(ClaimTypes.Name, user.Username), // Standard claim for username
                new Claim(ClaimTypes.Email, user.Email), // Standard claim for email
                // Add other claims as needed, e.g., user roles, account type
                new Claim("account_type", user.AccountType.ToString())
            };

            var tokenDescriptor = new SecurityTokenDescriptor
            {
                Subject = new ClaimsIdentity(claims),
                Expires = DateTime.UtcNow.AddMinutes(jwtSettings.ExpirationMinutes), // Token expiration
                Issuer = jwtSettings.Issuer,
                Audience = jwtSettings.Audience,
                SigningCredentials = new SigningCredentials(new SymmetricSecurityKey(key), SecurityAlgorithms.HmacSha256Signature)
            };

            var tokenHandler = new JwtSecurityTokenHandler();
            var token = tokenHandler.CreateToken(tokenDescriptor);

            return tokenHandler.WriteToken(token);
        }

        // Optional: JwtSettings class to strongly type JWT configuration
        public class JwtSettings
        {
            public string Secret { get; set; } = string.Empty;
            public string Issuer { get; set; } = string.Empty;
            public string Audience { get; set; } = string.Empty;
            public int ExpirationMinutes { get; set; }
        }
    }
}