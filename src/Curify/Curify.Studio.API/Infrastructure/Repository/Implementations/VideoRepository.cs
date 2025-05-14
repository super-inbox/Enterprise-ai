using Curify.Studio.API.Entities; // Assuming Video, VideoLine entities and ApplicationDbContext are in Entities folder
using Curify.Studio.API.Infrastructure.Repository.Interfaces;
using Curify.Studio.API.Models.DtoParameters; // Assuming VideoResourceParameters is here
using Microsoft.EntityFrameworkCore;
using System.Linq; // Needed for .Skip() and .Take()

namespace Curify.Studio.API.Infrastructure.Repository.Implementations
{
    /// <summary>
    /// Implementation of the Video repository.
    /// </summary>
    public class VideoRepository : GenericRepository<Video>, IVideoRepository
    {
        public VideoRepository(ApplicationDbContext repositoryContext)
            : base(repositoryContext)
        {
        }

        /// <summary>
        /// Gets a video by its unique identifier.
        /// </summary>
        /// <param name="videoId">The video ID.</param>
        /// <returns>The Video entity or null if not found.</returns>
        public async Task<Video?> GetVideoAsync(int videoId)
        {
            return await FindByCondition(v => v.VideoId.Equals(videoId))
                .FirstOrDefaultAsync();
        }

        /// <summary>
        /// Gets a video by its unique identifier, including its associated lines.
        /// </summary>
        /// <param name="videoId">The video ID.</param>
        /// <returns>The Video entity with VideoLines or null if not found.</returns>
        public async Task<Video?> GetVideoWithLinesAsync(int videoId)
        {
            return await FindByCondition(v => v.VideoId.Equals(videoId))
                .Include(v => v.VideoLines) // Include the navigation property for VideoLines
                .FirstOrDefaultAsync();
        }

        /// <summary>
        /// Gets all videos for a specific user with pagination.
        /// </summary>
        /// <param name="userId">The ID of the user.</param>
        /// <param name="parameters">Pagination and filtering parameters.</param>
        /// <returns>A paginated list of Video entities.</returns>
        public async Task<IEnumerable<Video>> GetAllAsync(int userId, VideoResourceParameters parameters)
        {
             // Apply filtering based on parameters if needed
             var collection = FindByCondition(v => v.UserId.Equals(userId) && !v.IsDeleted); // Example filter: by user and not deleted

             // Apply sorting based on parameters if needed
             // Example: collection = parameters.OrderBy switch { ... }

             // Apply pagination
             return await collection
                 .Skip(parameters.PageSize * (parameters.PageNumber - 1))
                 .Take(parameters.PageSize)
                 .ToListAsync();

            // Note: For returning pagination metadata (TotalCount, HasNext, etc.),
            // you might need a custom PagedList class or return type
            // and calculate total count separately before applying Skip/Take.
        }

        /// <summary>
        /// Gets a single video line by its unique identifier.
        /// </summary>
        /// <param name="lineId">The video line ID.</param>
        /// <returns>The VideoLine entity or null if not found.</returns>
        public async Task<VideoLine?> GetVideoLineAsync(int lineId)
        {
             return await RepositoryContext.Set<VideoLine>()
                 .Where(line => line.LineId.Equals(lineId))
                 .FirstOrDefaultAsync();
        }

        // Implement other video-specific methods defined in IVideoRepository

        // Methods for VideoLine creation/update could be here or managed directly via the Video entity's ICollection<VideoLine>
        // public void CreateVideoLine(VideoLine videoLine) => RepositoryContext.Set<VideoLine>().Add(videoLine);
        // public void UpdateVideoLine(VideoLine videoLine) => RepositoryContext.Set<VideoLine>().Update(videoLine);
    }
}