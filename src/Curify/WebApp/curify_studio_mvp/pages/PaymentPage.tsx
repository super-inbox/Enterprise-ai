import React from "react";

const PaymentPage: React.FC = () => {
  return (
    <div className="p-6 max-w-lg mx-auto">
      <h2 className="text-xl font-bold mb-4">Buy Credits</h2>
      <ul className="space-y-4">
        <li className="border p-4 rounded">
          <h3 className="font-semibold">Basic Pack – $10</h3>
          <p>100 Credits</p>
          <button className="btn-primary mt-2">Buy</button>
        </li>
        <li className="border p-4 rounded">
          <h3 className="font-semibold">Pro Pack – $25</h3>
          <p>300 Credits</p>
          <button className="btn-primary mt-2">Buy</button>
        </li>
      </ul>
    </div>
  );
};

export default PaymentPage;