"use client";

import { zodResolver } from "@hookform/resolvers/zod";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import Link from "next/link";
import { useParams } from "next/navigation";
import { useState } from "react";
import { Controller, useForm } from "react-hook-form";
import { toast } from "sonner";
import InputField from "@/app/components/form/input-field";
import { Button } from "@/app/components/ui/button";
import { Form } from "@/app/components/ui/form";
import { petSchema, PetValues } from "@/app/schemas/pets/pet-schema";
import { AuthApi } from "@/app/service/endpoints/auth";
import { Pet, PetSpecies, PetsApi } from "@/app/service/endpoints/pets";
import { TutorsApi } from "@/app/service/endpoints/tutors";

const SPECIES: { value: PetSpecies; label: string }[] = [
  { value: "dog", label: "Cão" },
  { value: "cat", label: "Gato" },
  { value: "other", label: "Outro" },
];

const selectClass = "h-9 rounded-md border bg-transparent px-2 text-sm";

function speciesLabel(species: PetSpecies) {
  return SPECIES.find((item) => item.value === species)?.label ?? species;
}

function SpeciesSelect({
  value,
  onChange,
  label,
}: {
  value: PetSpecies | "";
  onChange: (species: PetSpecies) => void;
  label: string;
}) {
  return (
    <select
      aria-label={label}
      className={selectClass}
      value={value}
      onChange={(event) => onChange(event.target.value as PetSpecies)}
    >
      <option value="" disabled>
        Escolha a espécie
      </option>
      {SPECIES.map((item) => (
        <option key={item.value} value={item.value}>
          {item.label}
        </option>
      ))}
    </select>
  );
}

function PetForm({
  label,
  title,
  submitLabel,
  pending,
  initial,
  onSubmit,
  onCancel,
}: {
  label: string;
  title: string;
  submitLabel: string;
  pending: boolean;
  initial: { name: string; species?: PetSpecies };
  onSubmit: (values: PetValues) => void;
  onCancel?: () => void;
}) {
  const form = useForm<PetValues>({
    resolver: zodResolver(petSchema),
    defaultValues: { name: initial.name, species: initial.species },
  });

  return (
    <Form {...form}>
      <form
        aria-label={label}
        className="flex flex-col gap-4 rounded-md border p-4"
        onSubmit={form.handleSubmit(onSubmit)}
      >
        <h2 className="font-semibold">{title}</h2>
        <InputField control={form.control} name="name" label="Nome" />
        <Controller
          control={form.control}
          name="species"
          render={({ field, fieldState }) => (
            <div className="flex flex-col gap-1">
              <span className="font-bold">Espécie</span>
              <SpeciesSelect
                label="Espécie"
                value={field.value ?? ""}
                onChange={field.onChange}
              />
              {fieldState.error && (
                <p className="text-destructive text-sm">{fieldState.error.message}</p>
              )}
            </div>
          )}
        />
        <div className="flex gap-2">
          <Button type="submit" disabled={pending}>
            {submitLabel}
          </Button>
          {onCancel && (
            <Button type="button" variant="outline" onClick={onCancel}>
              Cancelar
            </Button>
          )}
        </div>
      </form>
    </Form>
  );
}

export default function TutorDetailPage() {
  const params = useParams<{ id: string }>();
  const tutorId = Number(params.id);
  const validId = Number.isInteger(tutorId) && tutorId > 0;
  const queryClient = useQueryClient();
  const [editing, setEditing] = useState<Pet | null>(null);
  const [createKey, setCreateKey] = useState(0);
  const me = useQuery({ queryKey: ["me"], queryFn: AuthApi.me });
  const canManage = me.data?.scopes.includes("pet:manage") ?? false;
  const tutor = useQuery({
    queryKey: ["tutor", tutorId],
    queryFn: () => TutorsApi.get(tutorId),
    enabled: validId,
    retry: false,
  });
  const pets = useQuery({
    queryKey: ["pets", tutorId],
    queryFn: () => PetsApi.list(tutorId),
    enabled: validId && tutor.isSuccess,
  });

  const refreshPets = () =>
    queryClient.invalidateQueries({ queryKey: ["pets", tutorId] });

  const create = useMutation({
    mutationFn: PetsApi.create,
    onSuccess: () => {
      setCreateKey((key) => key + 1);
      toast.success("Pet cadastrado.");
      refreshPets();
    },
  });
  const update = useMutation({
    mutationFn: PetsApi.update,
    onSuccess: () => {
      setEditing(null);
      toast.success("Pet atualizado.");
      refreshPets();
    },
  });

  return (
    <main className="flex flex-col gap-8">
      <Link href="/tutors" className="text-sm underline">
        Voltar para tutores
      </Link>

      {!validId && <p>Tutor não encontrado.</p>}

      {validId && tutor.isPending && <p className="text-muted-foreground">Carregando...</p>}

      {tutor.isError && (
        <div className="flex flex-col gap-3">
          <p>Não foi possível carregar o tutor.</p>
          <Button type="button" variant="outline" onClick={() => tutor.refetch()}>
            Tentar de novo
          </Button>
        </div>
      )}

      {tutor.isSuccess && (
        <>
          <div className="flex flex-col gap-1">
            <h1 className="text-2xl font-semibold tracking-tight">{tutor.data.name}</h1>
            <p className="text-sm">{tutor.data.phone}</p>
            <p className="text-sm">{tutor.data.is_active ? "Ativo" : "Inativo"}</p>
          </div>

          {canManage && (
            <PetForm
              key={createKey}
              label="Cadastrar pet"
              title="Novo pet"
              submitLabel="Cadastrar"
              pending={create.isPending}
              initial={{ name: "" }}
              onSubmit={(values) => create.mutate({ tutor_id: tutorId, ...values })}
            />
          )}

          {canManage && editing && (
            <PetForm
              key={editing.id}
              label="Editar pet"
              title={`Editar ${editing.name}`}
              submitLabel="Salvar"
              pending={update.isPending}
              initial={{ name: editing.name, species: editing.species }}
              onCancel={() => setEditing(null)}
              onSubmit={(values) => update.mutate({ id: editing.id, ...values })}
            />
          )}

          {pets.isPending && <p className="text-muted-foreground">Carregando pets...</p>}

          {pets.isError && (
            <div className="flex flex-col gap-3">
              <p>Não foi possível carregar os pets.</p>
              <Button type="button" variant="outline" onClick={() => pets.refetch()}>
                Tentar de novo
              </Button>
            </div>
          )}

          {pets.isSuccess && pets.data.length === 0 && <p>Nenhum pet cadastrado.</p>}

          {pets.isSuccess && pets.data.length > 0 && (
            <table className="w-full text-left text-sm">
              <thead>
                <tr className="border-b">
                  <th className="py-2">Nome</th>
                  <th>Espécie</th>
                  <th>Situação</th>
                  {canManage && <th>Ações</th>}
                </tr>
              </thead>
              <tbody>
                {pets.data.map((pet) => (
                  <tr key={pet.id} className="border-b align-top">
                    <td className="py-2 font-medium">{pet.name}</td>
                    <td className="py-2">{speciesLabel(pet.species)}</td>
                    <td className="py-2">{pet.is_active ? "Ativo" : "Inativo"}</td>
                    {canManage && (
                      <td className="py-2">
                        <Button
                          size="sm"
                          variant="outline"
                          onClick={() => setEditing(pet)}
                        >
                          Editar
                        </Button>
                      </td>
                    )}
                  </tr>
                ))}
              </tbody>
            </table>
          )}
        </>
      )}
    </main>
  );
}
