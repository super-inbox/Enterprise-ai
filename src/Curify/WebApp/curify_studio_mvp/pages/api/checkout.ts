import { NextApiRequest, NextApiResponse } from "next";
import Stripe from "stripe";

const stripe = new Stripe(process.env.STRIPE_SECRET_KEY!, {
  apiVersion: "2025-03-31.basil",
});

export default async function handler(req: NextApiRequest, res: NextApiResponse) {
  if (req.method !== "POST") {
    return res.status(405).json({ error: "Method not allowed" });
  }

  const { credits } = req.body;

  const priceIdMap: Record<number, string> = {
    50: "price_1RD0X1EcrTMt6NEqCAdSucba",
    100: "price_1RD0X1EcrTMt6NEqCAdSucba",
  };

  const priceId = priceIdMap[credits];
  if (!priceId) {
    return res.status(400).json({ error: "Invalid credit pack" });
  }

  try {
    const session = await stripe.checkout.sessions.create({
      mode: "payment",
      line_items: [
        {
          price: priceId, // 🔥 This must be a Price ID, e.g. price_1Pabc12345…
          quantity: 1,
        },
      ],
      success_url: `${req.headers.origin}/dashboard?success=true`,
      cancel_url: `${req.headers.origin}/dashboard?canceled=true`,
    });

    return res.status(200).json({ url: session.url });
  } catch (error) {
    console.error("❌ Stripe checkout session creation failed:", error);
    return res.status(500).json({ error: "Stripe checkout session failed." });
  }
}
