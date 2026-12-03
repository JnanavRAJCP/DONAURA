export default function Footer() {
  return (
    <footer className="border-t bg-gray-50">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6 text-sm text-gray-600 flex flex-col sm:flex-row items-center justify-between gap-2">
        <p>© {new Date().getFullYear()} DONAURA - Making charitable giving transparent and impactful</p>
        <p className="opacity-80">Empowering change, one donation at a time</p>
      </div>
    </footer>
  );
}
