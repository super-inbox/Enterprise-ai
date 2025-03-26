export const fetchData = async (url: string, method: string, body: unknown) => { 
    try {
        const response = await fetch(url, {
            method: method,
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify(body),
        });

        if (response.ok) {
            const data = await response.json();
            return { data };
        } else {
            return { error: response.statusText };
        }
    } catch (e) {
        return { error: e };
    }
 }
