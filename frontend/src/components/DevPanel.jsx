import { X, Download, Copy, ExternalLink, User, Phone, Mail, CreditCard, Video } from 'lucide-react'

export default function DevPanel({ isOpen, onClose }) {
    if (!isOpen) return null;

    const copyToClipboard = (text) => {
        navigator.clipboard.writeText(text);
        // Could add a toast here
    };

    const DemoField = ({ icon: Icon, label, value }) => (
        <div className="flex items-center justify-between p-3 bg-gray-50 dark:bg-slate-700/50 rounded-lg group">
            <div className="flex items-center gap-3">
                <Icon className="w-4 h-4 text-tata-blue-600 dark:text-tata-blue-400" />
                <div>
                    <p className="text-xs text-gray-500 dark:text-gray-400 font-medium">{label}</p>
                    <p className="text-sm font-semibold text-gray-800 dark:text-gray-200">{value}</p>
                </div>
            </div>
            <button
                onClick={() => copyToClipboard(value)}
                className="p-1.5 text-gray-400 hover:text-tata-blue-600 hover:bg-white dark:hover:bg-slate-600 rounded-md transition-all opacity-0 group-hover:opacity-100"
                title="Copy"
            >
                <Copy className="w-3.5 h-3.5" />
            </button>
        </div>
    );

    const AssetCard = ({ title, filename, desc }) => (
        <div className="p-3 border border-gray-200 dark:border-slate-700 rounded-lg bg-white dark:bg-slate-800">
            <div className="flex items-center justify-between mb-2">
                <span className="font-semibold text-sm text-gray-700 dark:text-gray-300">{title}</span>
                <span className="text-[10px] px-1.5 py-0.5 bg-green-100 text-green-700 rounded border border-green-200">
                    Auto-Verifies
                </span>
            </div>
            <div className="aspect-video bg-gray-100 dark:bg-slate-900 rounded mb-2 flex items-center justify-center relative group overflow-hidden border border-dashed border-gray-300 dark:border-slate-700">
                <img
                    src={`/demo-assets/${filename}`}
                    alt={title}
                    className="w-full h-full object-cover opacity-50 grayscale hover:grayscale-0 transition-all"
                    onError={(e) => {
                        e.target.onerror = null;
                        e.target.src = "https://placehold.co/600x400/e2e8f0/64748b?text=Demo+Image";
                    }}
                />
                <div className="absolute inset-0 flex items-center justify-center opacity-0 group-hover:opacity-100 bg-black/40 transition-opacity">
                    <a
                        href={`/demo-assets/${filename}`}
                        download
                        className="p-2 bg-white text-tata-blue-600 rounded-full shadow-lg hover:scale-110 transition-transform"
                        title="Download Asset"
                    >
                        <Download className="w-4 h-4" />
                    </a>
                </div>
            </div>
            <p className="text-xs text-gray-500 mb-2">{desc}</p>
        </div>
    );

    return (
        <div className="fixed right-0 top-0 h-full w-80 bg-white/95 dark:bg-zinc-900/95 backdrop-blur-2xl shadow-2xl transform transition-transform z-50 overflow-y-auto border-l border-white/20 dark:border-white/5 font-sans animate-slide-left">
            <div className="p-5 border-b border-slate-100 dark:border-zinc-800 flex items-center justify-between bg-gradient-to-r from-tata-blue-50 to-white dark:from-zinc-900 dark:to-zinc-950">
                <div>
                    <h2 className="text-lg font-display font-bold text-slate-800 dark:text-white flex items-center gap-2">
                        <User className="w-5 h-5 text-tata-blue-600" />
                        Hackathon Guide
                    </h2>
                    <p className="text-xs text-tata-blue-600 dark:text-tata-blue-400 font-semibold mt-0.5 uppercase tracking-wider">Dev Mode Active</p>
                </div>
                <button onClick={onClose} className="p-2 hover:bg-slate-100 dark:hover:bg-zinc-800 rounded-full transition-colors text-slate-500 hover:text-slate-700 dark:hover:text-zinc-300">
                    <X className="w-5 h-5" />
                </button>
            </div>

            <div className="p-5 space-y-8">

                {/* 1. Demo Credentials */}
                <section className="space-y-4">
                    <h3 className="text-xs font-bold uppercase tracking-widest text-slate-400 dark:text-zinc-500">Step 1: Introduction</h3>
                    <div className="space-y-3">
                        <div className="p-4 bg-tata-blue-50 dark:bg-tata-blue-900/10 text-tata-blue-800 dark:text-tata-blue-200 text-sm rounded-xl border border-tata-blue-100 dark:border-tata-blue-800/30 shadow-sm">
                            Tell the bot: <br />
                            <span className="font-mono font-bold block mt-1">"My name is Rajesh Kumar"</span>
                        </div>
                        <div className="space-y-2">
                            <DemoField icon={User} label="Demo Name" value="Rajesh Kumar" />
                            <DemoField icon={Phone} label="Phone Number" value="9876543210" />
                            <DemoField icon={Mail} label="Email" value="demo@hackathon.com" />
                        </div>
                    </div>
                </section>

                {/* 2. Demo Assets */}
                <section className="space-y-4">
                    <h3 className="text-xs font-bold uppercase tracking-widest text-slate-400 dark:text-zinc-500">Step 2: Verification</h3>
                    <p className="text-xs text-slate-500 dark:text-zinc-400 leading-relaxed">
                        Download these assets to pass the ID verification steps instantly.
                    </p>

                    <div className="space-y-3">
                        <AssetCard
                            title="Demo PAN Card"
                            filename="demopancard.jpg"
                            desc="Upload during PAN verification"
                        />

                        <AssetCard
                            title="Demo Aadhaar"
                            filename="demoadharcard.png"
                            desc="Upload during Aadhaar verification"
                        />
                    </div>

                    <div className="p-4 border border-purple-100 dark:border-purple-900/30 rounded-xl bg-purple-50/50 dark:bg-purple-900/10">
                        <div className="flex items-center justify-between mb-2">
                            <span className="font-semibold text-sm text-purple-900 dark:text-purple-200">Live Video</span>
                            <Video className="w-4 h-4 text-purple-600" />
                        </div>
                        <p className="text-xs text-purple-700 dark:text-purple-300 mb-3 leading-relaxed">
                            Dev mode <span className="font-bold">auto-accepts ANY video</span> file.
                        </p>
                        <div className="p-2 bg-white dark:bg-zinc-800 text-slate-600 dark:text-zinc-400 text-[10px] rounded border border-purple-100 dark:border-purple-900/30 shadow-sm">
                            Tip: Quick 1-sec selfie video works best.
                        </div>
                    </div>
                </section>

                {/* 3. Salary Slip */}
                <section className="space-y-4">
                    <h3 className="text-xs font-bold uppercase tracking-widest text-slate-400 dark:text-zinc-500">Step 3: Income Proof</h3>
                    <AssetCard
                        title="Salary Slip"
                        filename="salary_slip.pdf"
                        desc="Grants ₹12L loan approval"
                    />
                </section>

            </div>
        </div>
    );
}
