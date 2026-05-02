export default function SkeletonCard() {
  return (
    <div className="flex flex-col overflow-hidden rounded-[20px] border border-white/[0.06] bg-white/[0.02]">
      <div className="skeleton aspect-[16/11] w-full" />
      <div className="flex flex-1 flex-col gap-4 p-5">
        <div className="space-y-2">
          <div className="skeleton h-3.5 w-11/12 rounded-md" />
          <div className="skeleton h-3.5 w-7/12 rounded-md" />
        </div>
        <div className="skeleton mt-1 h-9 w-1/3 rounded-md" />
        <div className="mt-auto grid grid-cols-2 gap-2 border-t border-white/[0.05] pt-4">
          <div className="skeleton h-3 w-3/4 rounded" />
          <div className="skeleton h-3 w-2/3 rounded" />
          <div className="skeleton h-3 w-3/5 rounded" />
          <div className="skeleton h-3 w-3/4 rounded" />
        </div>
      </div>
    </div>
  );
}

export function SkeletonGrid({ count = 9 }: { count?: number }) {
  return (
    <div className="grid grid-cols-1 gap-5 sm:grid-cols-2 xl:grid-cols-3">
      {Array.from({ length: count }).map((_, i) => (
        <SkeletonCard key={i} />
      ))}
    </div>
  );
}
