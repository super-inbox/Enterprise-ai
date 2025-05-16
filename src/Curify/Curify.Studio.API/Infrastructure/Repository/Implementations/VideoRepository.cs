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
        /// Retrieves a paginated and sorted list of videos for a specific user.
        /// Does not include filtering/searching for now.
        /// </summary>
        /// <param name="userId">The ID of the user whose videos to retrieve.</param>
        /// <param name="parameters">Pagination parameters (PageNumber, PageSize).</param>
        /// <returns>An enumerable collection of videos.</returns>
        public async Task<IEnumerable<Video>> GetAllAsync(int userId, VideoResourceParameters parameters)
        {
            // Start with a queryable collection of non-deleted videos for the specific user
            var collection = RepositoryContext.Videos
                .Where(v => v.UserId == userId && !v.IsDeleted);

            // Apply simple sorting based on timestamp (e.g., UploadTimestamp)
            // Order by descending to get the most recent videos first.
            // If you prefer oldest first, change to OrderBy.
            collection = collection.OrderByDescending(v => v.UploadTimestamp);

            // Apply pagination
            // Calculate how many records to skip
            var skipAmount = (parameters.PageNumber - 1) * parameters.PageSize;

            // Execute the query to get the paged results
            var pagedCollection = await collection
                .Skip(skipAmount)
                .Take(parameters.PageSize)
                .ToListAsync(); // Materialize the query

            return pagedCollection;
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