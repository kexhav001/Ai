import express from "express";
import mongoose from "mongoose";
import cors from "cors";
import dotenv from "dotenv";

dotenv.config();

const app = express();
const PORT = process.env.PORT || 5000;
const MONGO_URI = process.env.MONGO_URI || "mongodb://localhost:27017/medixoinfo";

app.use(cors());
app.use(express.json());

// Medicine schema and model
const medicineSchema = new mongoose.Schema(
  {
    name: { type: String, required: true, index: true },
    description: { type: String },
    imageUrl: { type: String },
    saltComposition: { type: String },
    manufacturer: { type: String },
    category: { type: String },
  },
  {
    timestamps: true,
  }
);

medicineSchema.index({ name: "text", saltComposition: "text" });

const Medicine = mongoose.model("Medicine", medicineSchema);

// Connect to MongoDB
mongoose
  .connect(MONGO_URI, {
    dbName: "medixoinfo",
  })
  .then(() => {
    console.log("Connected to MongoDB");
  })
  .catch((err) => {
    console.error("MongoDB connection error:", err.message);
  });

// Basic routes
app.get("/", (req, res) => {
  res.json({ message: "MedixoInfo API is running" });
});

// Create a medicine
app.post("/api/medicines", async (req, res) => {
  try {
    const medicine = await Medicine.create(req.body);
    res.status(201).json(medicine);
  } catch (err) {
    res.status(400).json({ error: err.message });
  }
});

// Get all medicines with optional search and pagination
app.get("/api/medicines", async (req, res) => {
  try {
    const { q, page = 1, limit = 20 } = req.query;
    const query = {};

    if (q) {
      query.$text = { $search: q };
    }

    const skip = (Number(page) - 1) * Number(limit);

    const [items, total] = await Promise.all([
      Medicine.find(query).skip(skip).limit(Number(limit)).sort({ name: 1 }),
      Medicine.countDocuments(query),
    ]);

    res.json({
      items,
      total,
      page: Number(page),
      limit: Number(limit),
      totalPages: Math.ceil(total / Number(limit)),
    });
  } catch (err) {
    res.status(500).json({ error: err.message });
  }
});

// Get a single medicine by ID
app.get("/api/medicines/:id", async (req, res) => {
  try {
    const medicine = await Medicine.findById(req.params.id);
    if (!medicine) {
      return res.status(404).json({ error: "Medicine not found" });
    }
    res.json(medicine);
  } catch (err) {
    res.status(400).json({ error: err.message });
  }
});

// Update a medicine
app.put("/api/medicines/:id", async (req, res) => {
  try {
    const medicine = await Medicine.findByIdAndUpdate(req.params.id, req.body, {
      new: true,
      runValidators: true,
    });
    if (!medicine) {
      return res.status(404).json({ error: "Medicine not found" });
    }
    res.json(medicine);
  } catch (err) {
    res.status(400).json({ error: err.message });
  }
});

// Delete a medicine
app.delete("/api/medicines/:id", async (req, res) => {
  try {
    const medicine = await Medicine.findByIdAndDelete(req.params.id);
    if (!medicine) {
      return res.status(404).json({ error: "Medicine not found" });
    }
    res.json({ message: "Medicine deleted successfully" });
  } catch (err) {
    res.status(400).json({ error: err.message });
  }
});

app.listen(PORT, () => {
  console.log(`MedixoInfo API running on port ${PORT}`);
});

