import { ReactNode } from "react";
import { Wordmark } from "@/app/components/brand/wordmark";

export function AuthFrame({ title, children }: { title: string; children: ReactNode }) {
  return (
    <div className="flex min-h-screen bg-white">
      <section className="flex w-full justify-center bg-white px-6 pt-14 md:w-1/3 md:min-w-[340px] md:px-8">
        <div className="w-full max-w-[304px]">
          <Wordmark className="mb-14 w-full justify-center" />
          <h1 className="mb-6 text-2xl font-light text-[#50585c]">{title}</h1>
          {children}
        </div>
      </section>
      <aside className="hidden flex-1 flex-col justify-center bg-primary px-16 text-white lg:flex">
        <p className="max-w-lg text-4xl leading-tight font-light">
          A rotina da clínica em um só lugar.
        </p>
        <p className="mt-4 max-w-lg text-lg text-white/90">
          Equipe, tutores e pets, no fluxo de um sistema veterinário.
        </p>
      </aside>
    </div>
  );
}
