using Curify.Studio.API.Entities; // Assuming User entity is in Entities folder

namespace Curify.Studio.API.Infrastructure.Repository.Interfaces
{
    /// <summary>
    /// Interface for the User repository.
    /// </summary>
    public interface IUserRepository : IGenericRepository<User>
    {
        Task<User?> GetUserByIdAsync(int userId);
        Task<User?> GetUserByEmailAsync(string email); // Needed for login/registration
        // Add other user-specific methods here
    }
}