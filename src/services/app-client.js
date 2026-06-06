//
//
//


export class ApiClient 
{
    constructor ()
    {
        this.context = {};
        this.headers = { 'Content-Type': 'application/json',}
    }

    async get(url, data) {

        const opts = {
            url: url,
            method: 'GET',
            headers: this.headers,
            body: JSON.stringify(data)
        }

        return await this.fetch(opts);
    }

    async post(url, data) {

        const opts = {
            url: url,
            method: 'POST',
            headers: this.headers,
            body: JSON.stringify(data),
        }

        return await this.fetch(opts);
    }

    async fetch (opts) 
    {
        try
        {
            const response = await fetch(
                opts.url,
                {
                    method: opts.method,
                    headers: opts.headers,
                    body: opts.body,
                }
            );
            return await response.json()
        }
        catch (error)
        {
            console.error(error);
            return {
                error: error
            }
        }
    }
}


