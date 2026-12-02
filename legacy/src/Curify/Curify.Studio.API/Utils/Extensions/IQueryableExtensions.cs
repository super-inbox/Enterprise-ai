using Curify.Studio.API.Helpers;
using System.Linq.Dynamic.Core;

namespace Curify.Studio.API.Utils.Extensions
{
    public static class IQueryableExtensions
    {
        private const string OrderClauseDesc = "desc";

        private const string OrderClauseAsc = "asc";

        public static IQueryable<T> ApplySort<T>(
            this IQueryable<T> source,
            string orderBy,
            Dictionary<string, PropertyMappingValue> mapping) where T : class
        {
            ArgumentNullException.ThrowIfNull(source);
            ArgumentNullException.ThrowIfNull(mapping);
            if (string.IsNullOrWhiteSpace(orderBy))
            {
                return source;
            }

            List<string> orderByParts = [];
            var allQueryParts = orderBy.Split(",");
            foreach (var queryPart in allQueryParts)
            {
                var trimOrderBy = queryPart.Trim();
                var isDescending = trimOrderBy.EndsWith(OrderClauseDesc);
                var propertyName = isDescending ? queryPart[..(queryPart.Length - OrderClauseDesc.Length - 1)] : queryPart.Trim();
                if (!mapping.ContainsKey(propertyName))
                {
                    throw new ArgumentNullException($"Can't find mapping for Key{propertyName}");
                }

                var propertyMappingValue = mapping[propertyName];
                if (propertyMappingValue == null)
                {
                    throw new ArgumentNullException(nameof(propertyMappingValue));
                }

                foreach (var targetProperties in propertyMappingValue.TargetProperties)
                {
                    if (propertyMappingValue.Revert)
                    {
                        isDescending = !isDescending;
                    }

                    orderByParts.Add($"{targetProperties} " + (isDescending ? OrderClauseDesc : OrderClauseAsc));
                }
            }

            source = source.OrderBy(string.Join(',', orderByParts));
            return source;
        }
    }
}
