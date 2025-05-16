using Curify.Studio.API.Entities; // Assuming ApplicationDbContext is in Entities folder
using Curify.Studio.API.Infrastructure.Repository.Interfaces; // Needed for repository interfaces
using Curify.Studio.API.Infrastructure.Repository.Implementations; // Needed for repository interfaces

namespace Curify.Studio.API.Infrastructure.Repository
{
    /// <summary>
    /// Implementation of the repository wrapper, providing access to all specific repositories.
    /// </summary>
    public class RepositoryWrapper : IRepositoryWrapper
    {
        private ApplicationDbContext _repoContext;
        private IUserRepository? _userRepository;
        private IVideoRepository? _videoRepository;
        private ITransactionRepository? _transactionRepository; // Add private field
        // Add private fields for other specific repositories

        public IUserRepository Users
        {
            get
            {
                if (_userRepository == null)
                {
                    _userRepository = new UserRepository(_repoContext);
                }
                return _userRepository;
            }
        }

        public IVideoRepository Videos
        {
            get
            {
                if (_videoRepository == null)
                {
                    _videoRepository = new VideoRepository(_repoContext);
                }
                return _videoRepository;
            }
        }

        public ITransactionRepository Transactions // Add the public property implementation
        {
            get
            {
                if (_transactionRepository == null)
                {
                    _transactionRepository = new TransactionRepository(_repoContext);
                }
                return _transactionRepository;
            }
        }


        // Add properties for other specific repositories here

        public RepositoryWrapper(ApplicationDbContext repositoryContext)
        {
            _repoContext = repositoryContext;
        }

        /// <summary>
        /// Saves all changes made in the current unit of work to the database.
        /// </summary>
        public async Task SaveAsync()
        {
            await _repoContext.SaveChangesAsync();
        }
    }
}