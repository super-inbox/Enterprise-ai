using Curify.Studio.API.Entities; // Assuming ApplicationDbContext is in Entities folder
using Microsoft.EntityFrameworkCore;
using System.Linq.Expressions;

namespace Curify.Studio.API.Infrastructure.Repository
{
    /// <summary>
    /// Generic implementation of common database operations.
    /// </summary>
    /// <typeparam name="T">The entity type.</typeparam>
    public abstract class GenericRepository<T> : IGenericRepository<T> where T : class
    {
        protected ApplicationDbContext RepositoryContext { get; set; }

        public GenericRepository(ApplicationDbContext repositoryContext)
        {
            RepositoryContext = repositoryContext;
        }

        public IQueryable<T> FindAll() => RepositoryContext.Set<T>().AsNoTracking();

        public IQueryable<T> FindByCondition(Expression<Func<T, bool>> expression) =>
            RepositoryContext.Set<T>().Where(expression).AsNoTracking();

        public void Create(T entity) => RepositoryContext.Set<T>().Add(entity);

        public void Update(T entity) => RepositoryContext.Set<T>().Update(entity);

        public void Delete(T entity) => RepositoryContext.Set<T>().Remove(entity);
    }
}