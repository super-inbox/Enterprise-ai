using Curify.Studio.API.Entities; // Assuming User entity is in Entities folder

namespace Curify.Studio.API.Services
{
    /// <summary>
    /// Defines the contract for generating authentication tokens.
    /// </summary>
    public interface ITokenService
    {
        /// <summary>
        /// Generates an authentication token for the given user.
        /// </summary>
        /// <param name="user">The user entity for whom to generate the token.</param>
        /// <returns>A JWT string.</returns>
        string GenerateToken(User user);

        // Optional: Add methods for token validation or revocation if needed
        // bool ValidateToken(string token);
        // void BlacklistToken(string token);
    }
}