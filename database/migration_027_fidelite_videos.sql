-- =====================================================================
-- NovaSTEM : fidélité (J1, J7, J30) et visites venues des vidéos (11/12/2026)
-- Supabase → SQL Editor → New query → New blank query → coller → Run
--
-- 1. Deux nouveaux événements acceptés dans la table « stats » :
--    - « retour » : la personne rouvre l'app le lendemain (J1), la 2e semaine
--      (J7) ou le 2e mois (J30) après sa première ouverture. Envoyé une seule
--      fois par palier et par téléphone, toujours sans aucun identifiant.
--    - « page_app » : quelqu'un ouvre la page novastem…/app.html (le lien mis
--      sous les vidéos), avec le réseau d'où il vient (tiktok, instagram…).
-- 2. Fonction stats_fidelite : les totaux pour le tableau de bord (stats.html).
--
-- À lancer AVANT d'installer la prochaine version de l'app (sinon ces
-- événements sont refusés, sans gêne pour l'app). Le script peut être relancé.
-- =====================================================================

-- 1) Liste des événements acceptés (celle de la migration 006 + les 2 nouveaux)
alter table public.stats drop constraint if exists stats_evenement_check;
alter table public.stats add constraint stats_evenement_check check (evenement in (
  'installation','ouverture','lecture','article','favori','favori_retire',
  'masquee','source_masquee','partage','notif_ouverte','notif_formule','avis_demande',
  'signalement','avis','hors_ligne','memoire_videe','actif_jour','actif_mois',
  'retour','page_app'));

-- 2) Totaux de fidélité et de visites, sur les N derniers jours (90 par défaut)
create or replace function public.stats_fidelite(jours int default 90)
returns json
language sql
stable
security definer
set search_path = public
as $$
  with b as (
    select greatest(now() - make_interval(days => greatest(1, least(jours, 400))),
                    coalesce((select depuis from public.stats_reglages where id = 1), '-infinity'::timestamptz)) as debut
  ),
  e as (select s.* from public.stats_sans_robots() s, b where s.cree_le > b.debut)
  select json_build_object(
    'jours', greatest(1, least(jours, 400)),
    'installations', (select count(*) from e where evenement = 'installation'),
    'j1',  (select count(*) from e where evenement = 'retour' and valeur = 'J1'),
    'j7',  (select count(*) from e where evenement = 'retour' and valeur = 'J7'),
    'j30', (select count(*) from e where evenement = 'retour' and valeur = 'J30'),
    'pages', (select coalesce(json_agg(t order by t.n desc), '[]') from
               (select coalesce(nullif(valeur, ''), 'direct') as origine, count(*) as n
                from e where evenement = 'page_app' group by 1) t)
  );
$$;

grant execute on function public.stats_fidelite(int) to anon, authenticated;

-- Vérification : doit afficher une ligne avec 'retour' et 'page_app' dans la règle
select pg_get_constraintdef(oid) like '%page_app%' as migration_027_ok
from pg_constraint where conname = 'stats_evenement_check';
