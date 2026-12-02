namespace Curify.Studio.API.Infrastructure.Repository
{
    public interface IRepositoryBaseById<T, TId>
    {
        Task<T> GetByIdAsync(TId id);

        Task<bool> IsExistAsync(TId id);

        void SoftDelete(TId id);
    }
}
