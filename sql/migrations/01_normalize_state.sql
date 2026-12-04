-- Approved and applied December 4, 2026 after an isolated rollback rehearsal.
-- Historical migration: do not rerun on the already normalized live schema.
-- Any use on another database requires explicit owner approval.
-- Preserves every park and historical fact; converts state memberships to rows.
-- Existing app SQL keeps reading public.parks through a compatibility view.
BEGIN;
SET LOCAL lock_timeout = '5s';
SET LOCAL statement_timeout = '30s';
LOCK TABLE public.parks, public.visitation, public.weather IN ACCESS EXCLUSIVE MODE;
CREATE TEMP TABLE original_park_states ON COMMIT DROP AS SELECT park_code,state FROM public.parks;
CREATE TEMP TABLE original_park_readers ON COMMIT DROP AS
 SELECT grantee FROM information_schema.role_table_grants
 WHERE table_schema='public' AND table_name='parks' AND privilege_type='SELECT';
DO $$ BEGIN
 IF EXISTS (SELECT 1 FROM public.parks WHERE state IS NULL OR state !~ '^[A-Z]{2}(,[A-Z]{2})*$') THEN
   RAISE EXCEPTION 'State format requires review; migration aborted';
 END IF;
END $$;
CREATE TABLE public.states (state_code varchar(2) PRIMARY KEY CHECK (state_code ~ '^[A-Z]{2}$'));
CREATE TABLE public.park_state (
 park_code varchar NOT NULL REFERENCES public.parks(park_code),
 state_code varchar(2) NOT NULL REFERENCES public.states(state_code),
 PRIMARY KEY (park_code,state_code)
);
INSERT INTO public.states SELECT DISTINCT unnest(string_to_array(state,',')) FROM public.parks;
INSERT INTO public.park_state SELECT park_code,unnest(string_to_array(state,',')) FROM public.parks;
ALTER TABLE public.parks RENAME TO parks_entity;
ALTER TABLE public.parks_entity DROP COLUMN state;
CREATE VIEW public.parks WITH (security_invoker=true) AS
 SELECT p.park_code,p.park_name,string_agg(s.state_code,',' ORDER BY s.state_code)::varchar AS state,
        p.latitude,p.longitude
 FROM public.parks_entity p JOIN public.park_state s USING(park_code)
 GROUP BY p.park_code,p.park_name,p.latitude,p.longitude;
DO $$ BEGIN
 IF EXISTS (
   (SELECT park_code,state FROM original_park_states EXCEPT SELECT park_code,state FROM public.parks)
   UNION ALL
   (SELECT park_code,state FROM public.parks EXCEPT SELECT park_code,state FROM original_park_states)
 ) THEN RAISE EXCEPTION 'Compatibility check failed; migration aborted'; END IF;
END $$;
-- Existing FKs follow the renamed base-table identity automatically.
-- New objects must not inherit broader default grants. Restore only the
-- preexisting park readers' SELECT access to the same park/state information.
DO $$ DECLARE r record; t text; BEGIN
 FOREACH t IN ARRAY ARRAY['states','park_state','parks'] LOOP
   EXECUTE format('REVOKE ALL ON public.%I FROM PUBLIC',t);
   FOR r IN SELECT DISTINCT grantee FROM information_schema.role_table_grants
            WHERE table_schema='public' AND table_name=t LOOP
     IF r.grantee<>current_user THEN
       EXECUTE format('REVOKE ALL ON public.%I FROM %I',t,r.grantee);
     END IF;
   END LOOP;
   FOR r IN SELECT grantee FROM original_park_readers LOOP
     IF r.grantee='PUBLIC' THEN
       EXECUTE format('GRANT SELECT ON public.%I TO PUBLIC',t);
     ELSE
       EXECUTE format('GRANT SELECT ON public.%I TO %I',t,r.grantee);
     END IF;
   END LOOP;
 END LOOP;
END $$;
COMMIT;
