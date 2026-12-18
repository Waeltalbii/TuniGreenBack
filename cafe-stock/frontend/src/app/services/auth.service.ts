import { Injectable } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Router } from '@angular/router';
import { BehaviorSubject, firstValueFrom } from 'rxjs';
import { AuthResponse } from '../models/stock.models';
import { environment } from '../environment';

const SESSION_KEY = 'cafestock.session';
const MODE_KEY = 'cafestock.mode';

export type AppMode = 'local' | 'api';

@Injectable({ providedIn: 'root' })
export class AuthService {
  private readonly session$ = new BehaviorSubject<AuthResponse | null>(this.readSession());

  constructor(
    private readonly http: HttpClient,
    private readonly router: Router,
  ) {}

  get user(): AuthResponse | null {
    return this.session$.value;
  }

  get isLoggedIn(): boolean {
    return !!this.session$.value;
  }

  get mode(): AppMode {
    return (this.storage().getItem(MODE_KEY) as AppMode) || 'local';
  }

  async login(email: string, password: string, mode: AppMode): Promise<void> {
    this.storage().setItem(MODE_KEY, mode);
    if (mode === 'local') {
      if (email.trim().toLowerCase() !== 'admin@cafestock.tn' || password !== 'Admin123!') {
        throw new Error('Identifiants invalides');
      }
      this.setSession({
        token: 'local-demo',
        email: 'admin@cafestock.tn',
        fullName: 'Admin Café',
        role: 'ADMIN',
      });
      return;
    }
    const session = await firstValueFrom(
      this.http.post<AuthResponse>(`${environment.apiUrl}/auth/login`, { email, password }),
    );
    this.setSession(session);
  }

  logout(): void {
    this.storage().removeItem(SESSION_KEY);
    this.session$.next(null);
    void this.router.navigate(['/login']);
  }

  private setSession(session: AuthResponse): void {
    this.storage().setItem(SESSION_KEY, JSON.stringify(session));
    this.session$.next(session);
  }

  private readSession(): AuthResponse | null {
    const raw = this.storage().getItem(SESSION_KEY);
    return raw ? (JSON.parse(raw) as AuthResponse) : null;
  }

  private storage(): Storage {
    return localStorage;
  }
}
