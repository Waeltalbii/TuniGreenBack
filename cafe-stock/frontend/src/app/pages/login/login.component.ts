import { Component } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { Router } from '@angular/router';
import { AuthService, AppMode } from '../../services/auth.service';

@Component({
  selector: 'app-login',
  standalone: true,
  imports: [FormsModule],
  templateUrl: './login.component.html',
  styleUrl: './login.component.scss',
})
export class LoginComponent {
  email = 'admin@cafestock.tn';
  password = 'Admin123!';
  mode: AppMode = 'local';
  error = '';
  loading = false;

  constructor(
    private readonly auth: AuthService,
    private readonly router: Router,
  ) {
    this.mode = this.auth.mode;
  }

  async submit(): Promise<void> {
    this.error = '';
    this.loading = true;
    try {
      await this.auth.login(this.email, this.password, this.mode);
      await this.router.navigate(['/']);
    } catch (err) {
      this.error = err instanceof Error ? err.message : 'Connexion impossible';
    } finally {
      this.loading = false;
    }
  }
}
