using Curify.Studio.API.Entities; // Assuming User entity is in Entities folder and ApplicationDbContext is in Entities folder
using Curify.Studio.API.Infrastructure.Repository.Interfaces;
using Microsoft.EntityFrameworkCore;

namespace Curify.Studio.API.Infrastructure.Repository.Implementations
{
    /// <summary>
    /// Implementation of the User repository.
    /// </summary>
    public class UserRepository : GenericRepository<User>, IUserRepository
    {
        public UserRepository(ApplicationDbContext repositoryContext)
            : base(repositoryContext)
        {
        }

        /// <summary>
        /// Gets a user by their unique identifier.
        /// </summary>
        /// <param name="userId">The user ID.</param>
        /// <returns>The User entity or null if not found.</returns>
        public async Task<User?> GetUserByIdAsync(int userId)
        {
            return await FindByCondition(u => u.UserId.Equals(userId))
                .FirstOrDefaultAsync();
        }

        /// <summary>
        /// Gets a user by their email address.
        /// </summary>
        /// <param name="email">The user's email.</param>
        /// <returns>The User entity or null if not found.</returns>
        public async Task<User?> GetUserByEmailAsync(string email)
        {
            return await FindByCondition(u => u.Email.Equals(email))
                .FirstOrDefaultAsync();
        }

        // Implement other user-specific methods defined in IUserRepository
    }
}