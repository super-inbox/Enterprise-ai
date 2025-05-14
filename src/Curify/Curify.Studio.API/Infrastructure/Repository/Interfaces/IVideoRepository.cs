using Curify.Studio.API.Entities; // Assuming Video and VideoLine entities are in Entities folder
using Curify.Studio.API.Models.DtoParameters; // Assuming VideoResourceParameters is here

namespace Curify.Studio.API.Infrastructure.Repository.Interfaces
{
    /// <summary>
    /// Interface for the Video repository.
    /// </summary>
    public interface IVideoRepository : IGenericRepository<Video>
    {
        Task<Video?> GetVideoAsync(int videoId);
        Task<Video?> GetVideoWithLinesAsync(int videoId); // To get video and its lines for editing/details
        Task<IEnumerable<Video>> GetAllAsync(int userId, VideoResourceParameters parameters); // For pagination
        Task<VideoLine?> GetVideoLineAsync(int lineId); // To get a single line for updating
        // Add methods for creating/updating VideoLine entities if not handled by GenericRepository
        // Task CreateVideoLine(VideoLine videoLine);
        // Task UpdateVideoLine(VideoLine videoLine);
        // Add methods related to linking original/translated videos if needed
        // Task<Video?> GetVideoWithTranslationsAsync(int videoId);
    }
}