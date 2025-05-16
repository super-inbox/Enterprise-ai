using Curify.Studio.API.Infrastructure.Repository.Interfaces;

namespace Curify.Studio.API.Infrastructure.Repository
{
    /// <summary>
    /// Interface for the repository wrapper, providing access to all specific repositories.
    /// </summary>
    public interface IRepositoryWrapper
    {
        IUserRepository Users { get; }
        IVideoRepository Videos { get; }
        // Add interfaces for other specific repositories here
        ITransactionRepository Transactions { get; } // Add the Transaction repository interface

        Task SaveAsync(); // Method to save all changes in the current unit of work
    }
}