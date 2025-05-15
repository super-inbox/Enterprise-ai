using Curify.Studio.API.Entities; // Assuming ApplicationDbContext is in Entities folder
using Curify.Studio.API.Infrastructure.Repository.Interfaces;
using Curify.Studio.API.Infrastructure.Repository.Implementations;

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